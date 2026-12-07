// The repository and its star count. Read once at build time; the badge refreshes it in the browser.
export const REPO = "rob1-alt/ui-taste";
export const REPO_URL = `https://github.com/${REPO}`;

export async function getStars(): Promise<number | null> {
  try {
    const r = await fetch(`https://api.github.com/repos/${REPO}`, { headers: { Accept: "application/vnd.github+json" }, signal: AbortSignal.timeout(5000) });
    if (!r.ok) return null;
    const j = await r.json();
    return typeof j.stargazers_count === "number" ? j.stargazers_count : null;
  } catch {
    return null;
  }
}

import snapshot from "./stargazers.json";

export type Stargazer = { login: string; avatar: string; url: string };

// Everyone who starred the repo, oldest first. GitHub only lists stargazers to signed-in callers:
// with GITHUB_TOKEN set (Vercel env) the list is read live, otherwise the snapshot in stargazers.json
// (refresh it with: gh api --paginate repos/rob1-alt/ui-taste/stargazers ... , see web/README.md).
export async function getStargazers(): Promise<Stargazer[]> {
  const token = process.env.GITHUB_TOKEN;
  if (token) {
    const out: Stargazer[] = [];
    try {
      for (let page = 1; page <= 10; page++) {
        const r = await fetch(`https://api.github.com/repos/${REPO}/stargazers?per_page=100&page=${page}`, { headers: { Accept: "application/vnd.github+json", Authorization: `Bearer ${token}` }, signal: AbortSignal.timeout(5000) });
        if (!r.ok) { out.length = 0; break; }
        const list = (await r.json()) as { login?: string; avatar_url?: string; html_url?: string }[];
        for (const u of list) if (u.login && u.avatar_url && u.html_url) out.push({ login: u.login, avatar: u.avatar_url, url: u.html_url });
        if (list.length < 100) break;
      }
    } catch { out.length = 0; }
    if (out.length >= snapshot.length) return out;
  }
  return snapshot as Stargazer[];
}
