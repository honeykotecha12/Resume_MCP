// Reads the Overleaf session cookie (extensions may; web pages may not) and hands it to the open connector
// sign-in tab, but ONLY if that tab's origin equals the connector address saved by the user. The cookie is
// passed to the page as a DOM event; the extension itself makes no network requests.

const COOKIE_NAMES = ["overleaf_session2", "sharelatex.sid"];
const ORIGINS = ["https://www.overleaf.com", "https://overleaf.com"];
const msg = document.getElementById("msg");
const btn = document.getElementById("connect");
const originInput = document.getElementById("origin");

function show(text, cls) {
  msg.className = cls || "";
  msg.textContent = text;
}

function parseOrigin(value) {
  try {
    const u = new URL(value.trim());
    const local = u.hostname === "localhost" || u.hostname === "127.0.0.1";
    if (u.protocol !== "https:" && !(local && u.protocol === "http:")) return null;
    return u.origin;
  } catch {
    return null;
  }
}

async function findSession() {
  for (const url of ORIGINS) {
    for (const name of COOKIE_NAMES) {
      const c = await chrome.cookies.get({ url, name });
      if (c && c.value) return `${c.name}=${c.value}`;
    }
  }
  return null;
}

chrome.storage.local.get("connectorOrigin").then(({ connectorOrigin }) => {
  if (connectorOrigin) originInput.value = connectorOrigin;
});

btn.addEventListener("click", async () => {
  btn.disabled = true;
  try {
    const allowed = parseOrigin(originInput.value);
    if (!allowed) return show("Enter your connector address, e.g. https://resume.yourdomain.com", "err");
    await chrome.storage.local.set({ connectorOrigin: allowed });

    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab || !tab.id || !tab.url) return show("Open the connector sign-in tab (started from Claude) and click Connect there.", "err");
    if (new URL(tab.url).origin !== allowed) {
      return show(`This tab is not ${allowed}. Switch to the sign-in tab that Claude opened and click Connect there.`, "err");
    }

    const session = await findSession();
    if (!session) {
      return show("You are not signed in to Overleaf in this browser. Sign in at overleaf.com, then come back to this tab and click Connect.", "err");
    }

    const [res] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      world: "MAIN",
      args: [session],
      func: (value) => {
        if (!document.querySelector('meta[name="resume-connector-login"]')) return false;
        window.dispatchEvent(new CustomEvent("overleaf-session", { detail: value }));
        return true;
      },
    });
    if (res && res.result) show("Connected. You can go back to Claude.", "ok");
    else show("This page is not the connector sign-in page. Reopen it from Claude.", "err");
  } catch (e) {
    show("Something went wrong: " + e.message, "err");
  } finally {
    btn.disabled = false;
  }
});
