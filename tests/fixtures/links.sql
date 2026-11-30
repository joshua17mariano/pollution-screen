CREATE TABLE sec_issuers(
    cik VARCHAR, pool VARCHAR, issuer VARCHAR, sic VARCHAR, first_filing VARCHAR,
    last_filing VARCHAR, first_10k VARCHAR, last_10k VARCHAR
);
INSERT INTO sec_issuers VALUES
    ('0000000001','current','Acme Corp','2819','2019-01-01','2023-12-01','2020-01-01','2023-02-01'),
    ('0000000002','current','Other Holdings','2819','2019-01-01','2024-12-01','2019-01-01','2024-02-01');

CREATE TABLE sec_names(cik VARCHAR, name VARCHAR, name_kind VARCHAR, name_from VARCHAR, name_to VARCHAR);
INSERT INTO sec_names VALUES
    ('0000000001','Acme Corp','current',NULL,NULL),
    ('0000000002','Other Holdings','current',NULL,NULL),
    ('0000000001','Shared Name','former','2015-03-01','2018-02-01'),
    ('0000000002','Shared Name','former','2016-03-01','2020-01-01');

CREATE TABLE sec_exchange(cik VARCHAR, name VARCHAR, ticker VARCHAR, exchange VARCHAR);
CREATE TABLE tri_type4(ry INTEGER, trifid VARCHAR, submitted_parent VARCHAR);
INSERT INTO tri_type4 VALUES
    (2020,'pre-fill',NULL), (2021,'fill','NA'), (2022,'real-parent','Other Holdings'),
    (2021,'ambiguous','Shared Name'), (2019,'early','Acme Corp'),
    (2024,'late','Acme Corp'), (2022,'approved','New Subsidiary'),
    (2023,'outside-alias','New Subsidiary'), (2020,'before-alias','New Subsidiary'),
    (2021,'start-alias','New Subsidiary'), (2022,'unapproved','Unreviewed Subsidiary');

CREATE TABLE tri_type1a(ry INTEGER, trifid VARCHAR, reported_parent VARCHAR);
INSERT INTO tri_type1a VALUES (2020,'pre-fill','Acme Corp'), (2021,'fill','Acme Corp'), (2022,'real-parent','Acme Corp'), (2021,'missing-type4','Acme Corp');

CREATE TABLE load_manifest(
    table_name VARCHAR, source_file VARCHAR, source_member VARCHAR, row_count BIGINT, sha256 VARCHAR
);
