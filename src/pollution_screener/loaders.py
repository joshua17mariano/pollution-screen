"""Load the cached EPA and SEC extracts without network access."""

import csv
import hashlib
import io
import json
import re
import tempfile
import zipfile
from contextlib import contextmanager, nullcontext
from datetime import date
from pathlib import Path

from .financial import OBSERVATION_COLUMNS, OBSERVATION_TYPES, financial_tag_index, observation_rows
from .rules import config_hash, onsite_pounds

TRI_1A = {
    "ry": "REPORTING YEAR",
    "form_id": "DOCUMENT CONTROL NUMBER",
    "trifid": "TRIFD",
    "facility": "FACILITY NAME",
    "state": "FACILITY STATE",
    "naics": "PRIMARY NAICS CODE",
    "chemical": "CHEMICAL NAME",
    "cas": "CAS NUMBER",
    "form": "FORM TYPE",
    "unit": "UNIT OF MEASURE",
    "onsite_raw": "TOTAL ON-SITE RELEASES",
    "offsite_disposal_raw": "TOTAL TRANSFERRED OFF SITE FOR DISPOSAL",
    "reported_parent": "PARENT COMPANY NAME",
    "standardized_parent": "STANDARDIZED PARENT COMPANY NAME",
}
TRI_4 = {
    "ry": "REPORTING YEAR",
    "trifid": "TRIFD",
    "submitted_facility": "SUBMITTED FACILITY NAME",
    "submitted_parent": "SUBMITTED PARENT COMPANY NAME",
    "submitted_standardized_parent": "SUBMITTED STANDARDIZED PARENT COMPANY NAME",
    "submitted_parent_db": "SUBMITTED PARENT COMPANY DB NR",
    "first_ry": "FIRST YEAR THE FACILITY REPORTED",
    "last_ry": "LAST YEAR THE FACILITY REPORTED",
    "forms_submitted": "NUMBER OF FORMS SUBMITTED",
    "registry_id": "EPA REGISTRY ID",
}
ECHO_MEMBERS = {
    "echo_cases": "CASE_ENFORCEMENTS.csv",
    "echo_facilities": "CASE_FACILITIES.csv",
    "echo_penalties": "CASE_PENALTIES.csv",
    "echo_conclusions": "CASE_ENFORCEMENT_CONCLUSIONS.csv",
    "echo_milestones": "CASE_MILESTONES.csv",
}


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sql_string(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def submission_tickers(cik, submission):
    symbols = submission.get("tickers") or []
    exchanges = submission.get("exchanges") or []
    aligned = len(symbols) == len(exchanges)
    return [(cik, symbol, exchanges[i] if aligned else None) for i, symbol in enumerate(symbols) if symbol]


class Loader:
    def __init__(self, db, cache: Path, pool: Path, config: dict, workspace: Path, *, phase3b: bool = False):
        self.db = db
        self.cache = cache
        self.pool = pool
        self.config = config
        self.workspace = workspace
        self.hashes: dict[Path, str] = {}
        self.manifest: list[tuple] = []
        self.missing_facts: list[tuple] = []
        self.phase3b = phase3b
        self.financial_manifest: list[tuple] = []

    def record(self, table: str, path: Path, rows: int, member: str = "", *, financial: bool = False) -> None:
        if path not in self.hashes:
            self.hashes[path] = sha256(path)
        loc = str(path.relative_to(self.workspace)) if path.is_relative_to(self.workspace) else str(path)
        target = self.financial_manifest if financial else self.manifest
        target.append((table, loc, member, rows, self.hashes[path]))

    @contextmanager
    def stage(self, table: str, columns: tuple, numeric: dict | None = None):
        # Stage as CSV with explicit types, preserving identifiers and leading zeros.
        numeric = numeric or {}
        types = ", ".join(f"{sql_string(name)}: {sql_string(numeric.get(name, 'VARCHAR'))}" for name in columns)
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "rows.csv"
            with path.open("w", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(columns)
                yield writer
            self.db.execute(
                f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM read_csv("
                f"?, header=true, delim=',', quote='\"', columns={{{types}}})", [str(path)]
            )

    def load(self) -> None:
        if self.config["release"] != {
            "form": "R", "measure": "on_site_total", "grams_per_pound": 453.59237,
            "keep_zeros": True, "include_transfers": False,
        }:
            raise ValueError("The configured release measure must use Form R on-site pounds and preserve zeros")
        self.load_tri()
        self.load_frs()
        self.load_echo()
        pool = self.load_submissions()
        self.load_revenue(pool)
        self.load_exchange()
        columns = ("table_name", "source_file", "source_member", "row_count", "sha256")
        with self.stage("load_manifest", columns, {"row_count": "BIGINT"}) as out:
            out.writerows(sorted(self.manifest))
        if self.phase3b:
            with self.stage("b2_source_manifest", columns, {"row_count": "BIGINT"}) as out:
                out.writerows(sorted(self.financial_manifest))

    def load_tri(self) -> None:
        raw = self.config["raw"]
        for group, table, fields in (("1a", "tri_type1a", TRI_1A), ("4", "tri_type4", TRI_4)):
            extra = ("onsite_lb", "conversion_status") if group == "1a" else ()
            columns = ("source_row", *fields, *extra)
            with self.stage(table, columns, {"source_row": "INTEGER", "ry": "INTEGER", "onsite_lb": "DOUBLE"}) as out:
                for ry in range(raw["first_ry"], raw["last_ry"] + 1):
                    path = self.cache / f"tri/plus_{ry}.zip"
                    with zipfile.ZipFile(path) as archive:
                        member, = (m for m in archive.namelist() if f"_{group}_" in m.lower())
                        with io.TextIOWrapper(archive.open(member), encoding="cp1252", errors="replace") as stream:
                            header = stream.readline().rstrip("\r\n").split("\t")
                            index = {re.sub(r"^\d+\s*\.\s*", "", name.strip()).upper(): pos
                                     for pos, name in enumerate(header)}
                            positions = [index[name] for name in fields.values()]
                            count = 0
                            for row, line in enumerate(stream, 2):
                                pieces = line.rstrip("\r\n").split("\t")
                                values = [pieces[pos].strip() for pos in positions]
                                if int(values[0]) != ry:
                                    raise ValueError(f"{member}:{row} has unexpected reporting year")
                                if group == "1a":
                                    source = dict(zip(fields, values))
                                    if source["form"] != "R":
                                        values.extend((None, "excluded form"))
                                    elif source["unit"].casefold() not in ("pounds", "grams"):
                                        values.extend((None, "unverified unit"))
                                    else:
                                        amount = onsite_pounds(source["onsite_raw"], source["unit"], source["form"], self.config["release"])
                                        values.extend((amount, "converted" if amount is not None else "missing quantity"))
                                out.writerow((row, *values))
                                count += 1
                        self.record(table, path, count, member)

    def load_frs(self) -> None:
        path = self.cache / "echo/frs.zip"
        member = "FRS_PROGRAM_LINKS.csv"
        with zipfile.ZipFile(path) as archive, io.TextIOWrapper(
            archive.open(member), encoding="utf-8-sig", newline=""
        ) as stream, self.stage("frs_tris", ("registry_id", "trifid")) as out:
            count = 0
            for row in csv.DictReader(stream):
                if row["PGM_SYS_ACRNM"] == "TRIS":
                    out.writerow((row["REGISTRY_ID"], row["PGM_SYS_ID"]))
                    count += 1
        self.record("frs_tris", path, count, member)

    def load_echo(self) -> None:
        path = self.cache / "echo_cases/echo_cases.zip"
        with zipfile.ZipFile(path) as archive:
            for table, member in ECHO_MEMBERS.items():
                with io.TextIOWrapper(archive.open(member), encoding="utf-8-sig", newline="") as stream:
                    reader = csv.reader(stream)
                    fields = tuple(field.lower() for field in next(reader))
                    count = 0
                    with self.stage(table, fields) as out:
                        for row in reader:
                            if len(row) != len(fields):
                                raise ValueError(f"Unexpected column count in {member}, record {count + 1}")
                            out.writerow(row)
                            count += 1
                self.record(table, path, count, member)

    def load_submissions(self) -> list[str]:
        path = self.cache / "phase1b/submissions.zip"
        with self.pool.open(newline="") as stream:
            pool = {row["cik"]: row["pool"] for row in csv.DictReader(stream)}
        with self.stage("issuer_pool", ("cik", "pool")) as out:
            out.writerows(sorted(pool.items()))
        self.record("issuer_pool", self.pool, len(pool))
        issuer_fields = ("cik", "pool", "issuer", "sic", "first_filing", "last_filing", "first_10k", "last_10k")
        name_fields = ("cik", "name", "name_kind", "name_from", "name_to")
        filing_fields = ("cik", "accession", "form", "filed", "report_date", "items")
        filing_stage = (self.stage("sec_financial_filing_cache", filing_fields,
                                  {"filed": "DATE", "report_date": "DATE"})
                        if self.phase3b else nullcontext())
        ticker_stage = (self.stage("sec_submission_tickers", ("cik", "ticker", "exchange"))
                        if self.phase3b else nullcontext())
        filing_count = 0
        with zipfile.ZipFile(path) as archive, self.stage("sec_issuers", issuer_fields) as issuers, self.stage(
            "sec_names", name_fields,
        ) as names, filing_stage as filings_out, ticker_stage as tickers_out:
            name_count = 0
            for cik, label in sorted(pool.items()):
                main = f"CIK{cik}.json"
                if main not in archive.NameToInfo:
                    raise ValueError(f"NOT VERIFIED: cached SEC submission missing for CIK {cik}; no network request made")
                j = json.loads(archive.read(main))
                if tickers_out is not None:
                    tickers_out.writerows(submission_tickers(cik, j))
                filings = j["filings"]
                blocks = [filings["recent"]]
                for page in filings["files"]:
                    if page["name"] not in archive.NameToInfo:
                        raise ValueError(f"NOT VERIFIED: cached older SEC submission missing: {page['name']}")
                    blocks.append(json.loads(archive.read(page["name"])))
                rows = sorted((day, form) for block in blocks
                              for day, form in zip(block["filingDate"], block["form"]) if day)
                if filings_out is not None:
                    filing_rows = set()
                    for block in blocks:
                        keys = ("accessionNumber", "form", "filingDate", "reportDate", "items")
                        for accession, form, filed, report_date, items in zip(*(block[key] for key in keys)):
                            item_codes = re.split(r"[,;\s]+", items or "")
                            if accession and filed and (form in ("10-K", "10-K/A")
                                                        or (form in ("8-K", "8-K/A") and "1.03" in item_codes)):
                                filing_rows.add((cik, accession, form, filed, report_date or "", items or ""))
                    filings_out.writerows(sorted(filing_rows))
                    filing_count += len(filing_rows)
                ks = [day for day, form in rows if form == "10-K"]
                issuers.writerow((cik, label, j["name"], j.get("sic"), rows[0][0] if rows else None,
                                  rows[-1][0] if rows else None, ks[0] if ks else None, ks[-1] if ks else None))
                names.writerow((cik, j["name"], "current", None, None))
                for former in j["formerNames"]:
                    names.writerow((cik, former["name"], "former", former.get("from"), former.get("to")))
                name_count += 1 + len(j["formerNames"])
        self.record("sec_issuers", path, len(pool))
        self.record("sec_names", path, name_count)
        if self.phase3b:
            self.db.execute("""
                CREATE TABLE sec_annual_filings AS
                SELECT DISTINCT cik,accession,form,filed,report_date FROM sec_financial_filing_cache
                WHERE form IN ('10-K','10-K/A');
                CREATE TABLE sec_bankruptcy_items AS
                SELECT DISTINCT cik,accession,form,filed FROM sec_financial_filing_cache
                WHERE form IN ('8-K','8-K/A');
            """)
            self.record("sec_financial_filing_cache", path, filing_count, financial=True)
        return sorted(pool)

    def load_revenue(self, pool: list[str]) -> None:
        path = self.cache / "phase1b/companyfacts.zip"
        raw = self.config["raw"]
        minimum, maximum = raw["annual_duration_days"]
        request_log = self.workspace / "outputs/companyfacts_requests.csv"
        with request_log.open(newline="") as stream:
            http_404 = {row["cik"] for row in csv.DictReader(stream) if row["http_status"] == "404"}
        columns = ("cik", "fiscal_year", "period_start", "period_end", "filed", "accession", "taxonomy", "tag", "unit", "value", "form")
        unique = set()
        financial_stage = (self.stage("financial_observations", OBSERVATION_COLUMNS, OBSERVATION_TYPES)
                           if self.phase3b else nullcontext())
        tag_index = financial_tag_index(raw)
        financial_count = 0
        with zipfile.ZipFile(path) as archive, self.stage(
            "sec_revenue_facts", columns, {"fiscal_year": "INTEGER", "value": "DOUBLE"}
        ) as out, financial_stage as finance_out:
            for cik in pool:
                member = f"CIK{cik}.json"
                if member not in archive.NameToInfo:
                    status = "no Company Facts at the SEC (HTTP 404)" if cik in http_404 else "NOT VERIFIED"
                    self.missing_facts.append((cik, status, "No Company Facts member in cached ZIP"))
                    continue
                facts = json.loads(archive.read(member))["facts"]
                if finance_out is not None:
                    annual = observation_rows(cik, facts, raw, tag_index)
                    finance_out.writerows(annual)
                    financial_count += len(annual)
                for taxonomy, tags in sorted(facts.items()):
                    for tag in raw["revenue_tags"]:
                        for unit, observations in sorted(tags.get(tag, {}).get("units", {}).items()):
                            if not re.fullmatch(r"[A-Z]{3}", unit):
                                continue
                            for observation in observations:
                                start, end = observation.get("start"), observation.get("end")
                                filed, form = observation.get("filed"), observation.get("form")
                                if not (start and end and filed and form in raw["annual_forms"]):
                                    continue
                                year = int(end[:4])
                                if not raw["first_ry"] <= year <= raw["last_ry"]:
                                    continue
                                duration = (date.fromisoformat(end) - date.fromisoformat(start)).days
                                if not minimum <= duration <= maximum:
                                    continue
                                value = observation.get("val")
                                if not isinstance(value, (int, float)):
                                    continue
                                row = (cik, year, start, end, filed, observation["accn"], taxonomy, tag, unit, value, form)
                                if row not in unique:
                                    unique.add(row)
                                    out.writerow(row)
        self.record("sec_revenue_facts", path, len(unique))
        if self.phase3b:
            self.record("financial_observations", path, financial_count, financial=True)
        with self.stage("sec_revenue_cache_gaps", ("cik", "status", "reason")) as out:
            out.writerows(self.missing_facts)
        self.record("sec_revenue_cache_gaps", path, len(self.missing_facts), "missing member scan")
        self.record("sec_revenue_cache_gaps", request_log,
                    sum(cik in http_404 for cik, _, _ in self.missing_facts), "cached HTTP 404 evidence")

    def load_exchange(self) -> None:
        path = self.cache / "phase1b/exchange.json"
        snapshot = json.loads(path.read_text())
        fields = snapshot["fields"]
        columns = ("cik", "name", "ticker", "exchange")
        positions = [fields.index(name) for name in columns]
        with self.stage("sec_exchange", columns) as out:
            for source in snapshot["data"]:
                cik, *rest = [source[index] for index in positions]
                out.writerow((str(cik).zfill(10), *rest))
        self.record("sec_exchange", path, len(snapshot["data"]))


def load_reconciliation(db, baselines: dict) -> list[tuple]:
    checks = [
        ("distinct TRI TRIFIDs", baselines["tri_trifids"], db.sql("SELECT count(DISTINCT trifid) FROM tri_type1a").fetchall()[0][0]),
        ("ICIS enforcement case rows", baselines["echo_cases"], db.sql("SELECT count(*) FROM echo_cases").fetchall()[0][0]),
    ]
    for table, label, baseline in (
        ("tri_type1a", "Type 1A forms", "tri_forms_by_ry"),
        ("tri_type4", "Type 4 rows", "type4_rows_by_ry"),
    ):
        observed = dict(db.sql(f"SELECT ry, count(*) FROM {table} GROUP BY ry").fetchall())
        for year, expected in sorted(baselines[baseline].items()):
            checks.append((f"{label} RY{year}", expected, observed.get(int(year), 0)))
    return [(measure, expected, actual, actual - expected) for measure, expected, actual in checks]


def attach_metadata(db, config: dict, *, schema: str = "main") -> dict:
    digest = config_hash(config)
    tables = [row[0] for row in db.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema=? AND table_type='BASE TABLE' ORDER BY 1
    """, [schema]).fetchall()]
    for table in tables:
        db.execute(f"COMMENT ON TABLE {schema}.{table} IS {sql_string('config_sha256=' + digest)}")
    return {"config_sha256": digest, "effective_config": config, "database_tables": tables}
