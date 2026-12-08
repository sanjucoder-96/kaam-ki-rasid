// Tiny fetch wrapper for the Kaam Ki Rasid API.
export async function api(path, { method = 'GET', body, form } = {}) {
  const opts = { method, headers: {} };
  if (form) {
    opts.body = form;
  } else if (body !== undefined) {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(path, opts);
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
