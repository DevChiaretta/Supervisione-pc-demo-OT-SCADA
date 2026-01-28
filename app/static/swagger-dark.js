(function () {
  function injectBanner() {
    const topbar = document.querySelector(".swagger-ui .topbar");
    if (!topbar) return;

    // avoid duplicates
    if (document.getElementById("scadaBanner")) return;

    const banner = document.createElement("div");
    banner.id = "scadaBanner";
    banner.style.display = "flex";
    banner.style.alignItems = "center";
    banner.style.gap = "10px";
    banner.style.padding = "10px 14px";
    banner.style.margin = "10px 12px";
    banner.style.border = "1px solid rgba(255,255,255,.10)";
    banner.style.borderRadius = "14px";
    banner.style.background = "rgba(0,0,0,.22)";
    banner.style.color = "rgba(232,240,251,.92)";
    banner.style.fontFamily = "system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif";

    banner.innerHTML = `
      <div style="width:34px;height:34px;border-radius:12px;border:1px solid rgba(255,255,255,.10);display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.03);">
        ⛭
      </div>
      <div style="display:flex;flex-direction:column;line-height:1.1">
        <div style="font-weight:900;letter-spacing:.2px">Supervisione PC – Demo (OT/SCADA)</div>
        <div style="font-size:12px;color:rgba(151,167,189,.95)">Swagger UI · Industrial Dark Skin</div>
      </div>
      <div style="margin-left:auto;display:flex;gap:8px;font-size:12px;">
        <a href="/ui/" style="color:rgba(232,240,251,.9);text-decoration:none;border-bottom:1px dashed rgba(255,255,255,.25)">UI</a>
        <a href="/metrics" target="_blank" style="color:rgba(232,240,251,.9);text-decoration:none;border-bottom:1px dashed rgba(255,255,255,.25)">Metrics</a>
      </div>
    `;

    topbar.appendChild(banner);
  }

  // Swagger mounts after load sometimes; retry a few times
  let tries = 0;
  const t = setInterval(() => {
    injectBanner();
    tries += 1;
    if (tries > 20) clearInterval(t);
  }, 250);
})();
