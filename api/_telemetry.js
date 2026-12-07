// Spotpuls non-blocking API usage telemetry helper (reports to isolated self-hosted Postgres collector)
import crypto from 'crypto';

const DEFAULT_TELEMETRY_URL = 'https://ad-o-matic.com/spotpuls-telemetry/ingest';

export function getTelemetryClientIp(req) {
    const xff = req.headers?.['x-forwarded-for'];
    if (typeof xff === 'string' && xff.trim()) {
        return xff.split(',')[0].trim();
    }
    const realIp = req.headers?.['x-real-ip'];
    if (typeof realIp === 'string' && realIp.trim()) {
        return realIp.trim();
    }
    return req.socket?.remoteAddress || 'unknown';
}

export function classifyClient(userAgent, referer, format) {
    const ua = String(userAgent || '').toLowerCase();
    const ref = String(referer || '').toLowerCase();
    const fmt = String(format || '').toLowerCase();

    if (ref.includes('spotpuls.app')) return 'Spotpuls Web';
    if (ua.includes('homeassistant') || ua.includes('home-assistant') || ua.includes('aiohttp') && fmt === 'ha') return 'Home Assistant';
    if (ua.includes('shelly') || fmt === 'shelly' || fmt === 'compact') return 'Shelly / IoT';
    if (ua.includes('evcc') || fmt === 'evcc') return 'EVCC';
    if (ua.includes('esphome')) return 'ESPHome';
    if (ua.includes('node-red')) return 'Node-RED';
    if (ua.includes('victron')) return 'Victron';
    if (ua.includes('python') || ua.includes('httpx') || ua.includes('aiohttp') || ua.includes('requests')) return 'Python';
    if (ua.includes('curl/') || ua.includes('wget/') || ua.includes('httpie')) return 'curl / CLI';
    if (ua.includes('dalvik') || ua.includes('okhttp') || ua.includes('android') || ua.includes('cfnetwork') || ua.includes('dart/')) return 'Mobile App';
    if (ua.includes('bot') || ua.includes('crawl') || ua.includes('spider') || ua.includes('google') || ua.includes('bing') || ua.includes('gpt') || ua.includes('claude')) return 'Bot / AI Agent';
    if (ua.includes('mozilla/') || ua.includes('chrome/') || ua.includes('safari/') || ua.includes('firefox/') || ua.includes('edg/')) return 'Browser';
    return 'Other';
}

export async function recordApiEvent(req, meta = {}) {
    try {
        const key = String(process.env.SPOTPULS_TELEMETRY_KEY || '').trim();
        if (!key) return;
        const url = String(process.env.SPOTPULS_TELEMETRY_URL || DEFAULT_TELEMETRY_URL).trim();
        if (!url) return;

        const ip = getTelemetryClientIp(req);
        const ipHash = crypto.createHash('sha256').update(`${ip}:${key}`).digest('hex').slice(0, 16);
        const userAgent = String(req.headers?.['user-agent'] || '').slice(0, 240);
        const referer = String(req.headers?.['referer'] || req.headers?.['origin'] || '');
        const country = String(req.headers?.['x-vercel-ip-country'] || req.headers?.['cf-ipcountry'] || '').toUpperCase().slice(0, 8);
        const endpoint = String(meta.endpoint || req.url || '/api/v1/prices').split('?')[0].slice(0, 48);
        const format = meta.format ? String(meta.format).slice(0, 24) : null;

        const payload = {
            endpoint,
            method: String(req.method || 'GET').slice(0, 10),
            status: Number(meta.status || 200),
            zone: meta.zone ? String(meta.zone).slice(0, 32) : null,
            format,
            clientType: classifyClient(userAgent, referer, format),
            userAgent,
            country,
            ipHash,
            postalOrQuery: meta.postalOrQuery ? String(meta.postalOrQuery).slice(0, 64) : null,
            latencyMs: Number.isFinite(meta.latencyMs) ? Math.max(0, Math.round(meta.latencyMs)) : 0,
            cacheHit: Boolean(meta.cacheHit),
            rateLimited: Boolean(meta.rateLimited)
        };

        await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Spotpuls-Ingest-Key': key
            },
            body: JSON.stringify(payload),
            signal: typeof AbortSignal !== 'undefined' && AbortSignal.timeout ? AbortSignal.timeout(650) : undefined
        }).catch(() => {});
    } catch (_) {
        // Never allow telemetry failures to affect API responses
    }
}
