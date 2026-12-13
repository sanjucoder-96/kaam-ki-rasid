// Tiny fetch wrapper for the Kaam Ki Rasid API.
// v1.11.0: `retries` re-sends the same request after a network drop or a 503 "busy" (server restarting, every line
// busy), waiting a little longer each time. Only use it with an Idempotency-Key header, which makes the server answer
// a repeat with its first answer instead of running it twice.
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export function idempotencyKey() {
  if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}-${Math.random().toString(36).slice(2)}`;
}

export async function api(path, { method = 'GET', body, form, headers = {}, retries = 0 } = {}) {
  const opts = { method, headers: { ...headers } };
  if (form) {
    opts.body = form;
  } else if (body !== undefined) {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body);
  }
  let res;
  for (let attempt = 0; ; attempt += 1) {
    try {
      res = await fetch(path, opts);
    } catch (e) {
      if (attempt >= retries) throw e;
      await sleep(700 * (attempt + 1));
      continue;
    }
    if (res.status === 503 && attempt < retries) {
      await sleep(700 * (attempt + 1));
      continue;
    }
    break;
  }
  const type = res.headers.get('content-type') || '';
  const data = type.includes('application/json') ? await res.json() : await res.text();
  if (res.status === 401 && data && data.detail === 'helper_login_required') {
    window.dispatchEvent(new CustomEvent('kkr-login-required'));
  }
  if (!res.ok) {
    const err = new Error((data && data.detail) || res.statusText || 'Request failed');
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

export function uploadFile(path, file, extra = {}) {
  const form = new FormData();
  form.append('file', file, file.name || 'upload');
  for (const [k, v] of Object.entries(extra)) form.append(k, v);
  return api(path, { method: 'POST', form });
}
