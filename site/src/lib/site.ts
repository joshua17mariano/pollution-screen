import config from '../site-config.json';
export const siteName: string = config.siteName ?? 'Pollution Screen';
export const contactOrReportUrl = config.contactOrReportUrl as string | null;
export const repositoryUrl = config.repositoryUrl as string | null;
