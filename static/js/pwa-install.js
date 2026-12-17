(() => {
  let deferredPrompt = null;
  const isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent);
  const isStandalone = window.matchStandalone || window.matchMedia("(display-mode: standalone)").matches;

  function ensureStyles() {
    if (document.getElementById("pwa-install-styles")) return;
    const style = document.createElement("style");
    style.id = "pwa-install-styles";
    style.textContent = `
      .pwa-install-banner{position:fixed;z-index:9999;left:50%;bottom:86px;transform:translateX(-50%);
      width:min(92vw,420px);display:flex;align-items:center;gap:10px;padding:10px 10px 10px 14px;
      border-radius:16px;background:#fff;color:#101426;box-shadow:0 12px 38px rgba(5,29,18,.24);border:1px solid #dce8df}
      .pwa-install-banner span{flex:1;font:800 13px 'Nunito Sans',sans-serif}
      .pwa-install-banner button{border:0;border-radius:10px;padding:9px 12px;background:#087832;color:#fff;font:900 12px 'Nunito Sans',sans-serif;cursor:pointer}
      .pwa-install-banner .pwa-close{background:transparent;color:#637168;font-size:20px;padding:4px 6px}
      @media(min-width:1025px){.pwa-install-banner{bottom:24px}}
    `;
    document.head.appendChild(style);
  }

  function showBanner(label, actionLabel) {
    ensureStyles();
    if (document.querySelector(".pwa-install-banner")) return;
    const banner = document.createElement("div");
    banner.className = "pwa-install-banner";
    const text = document.createElement("span");
    text.textContent = label;
    const action = document.createElement("button");
    action.type = "button";
    action.textContent = actionLabel;
    const close = document.createElement("button");
    close.type = "button";
    close.className = "pwa-close";
    close.setAttribute("aria-label", "Close");
    close.textContent = "×";
    action.addEventListener("click", async () => {
      if (deferredPrompt) {
        deferredPrompt.prompt();
        await deferredPrompt.userChoice;
        deferredPrompt = null;
        banner.remove();
      } else {
        banner.remove();
      }
    });
    close.addEventListener("click", () => banner.remove());
    banner.append(text, action, close);
    document.body.appendChild(banner);
  }

  window.addEventListener("beforeinstallprompt", event => {
    event.preventDefault();
    deferredPrompt = event;
    showBanner("Install NACOS Connect for quick access.", "Install");
  });

  window.NacosPWA = {
    async install() {
      if (isStandalone) {
        return { message: "NACOS Connect is already installed on this device." };
      }
      if (deferredPrompt) {
        deferredPrompt.prompt();
        const choice = await deferredPrompt.userChoice;
        deferredPrompt = null;
        return {
          message: choice.outcome === "accepted"
            ? "Installation started. NACOS Connect will be added to your device."
            : "Installation was cancelled. You can try again whenever the install option is available."
        };
      }
      if (isIOS) {
        return { message: "On iPhone or iPad, tap Share, then choose Add to Home Screen." };
      }
      return { message: "Your browser has not made installation available yet. Try using Chrome or Edge, or check its browser menu for Install app." };
    }
  };

  if (isIOS && !isStandalone) {
    showBanner("On iPhone/iPad: Share → Add to Home Screen.", "Got it");
  }

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    });
  }
})();
