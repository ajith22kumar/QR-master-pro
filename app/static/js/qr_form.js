// app/static/js/qr_form.js
// 1) Shows/hides the form fields relevant to the selected QR type.
// 2) Renders a lightweight client-side live preview using qrcode.js (CDN),
//    purely for visual feedback - the real QR is generated server-side on submit.

document.addEventListener("DOMContentLoaded", () => {
  const typeSelect = document.getElementById("qrType");
  const groups = document.querySelectorAll(".qr-group");
  const previewBox = document.getElementById("previewBox");

  function showGroupsFor(type) {
    groups.forEach((g) => {
      const types = g.dataset.qrGroup.split(" ");
      g.style.display = types.includes(type) ? "" : "none";
    });
  }

  if (typeSelect) {
    showGroupsFor(typeSelect.value);
    typeSelect.addEventListener("change", (e) => showGroupsFor(e.target.value));
  }

  // --- Live preview (best-effort; uses qrcode.js loaded from CDN) ---
  const script = document.createElement("script");
  script.src = "https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js";
  script.onload = initPreview;
  script.onerror = () => {
    if (previewBox) previewBox.innerHTML = '<span class="text-muted small">Live preview unavailable offline</span>';
  };
  document.body.appendChild(script);

  function initPreview() {
    const form = document.getElementById("qrForm");
    if (!form || !previewBox || typeof QRCode === "undefined") return;

    let qr = null;

    function currentPayloadGuess() {
      const type = typeSelect.value;
      const val = (name) => {
        const el = form.elements[name];
        return el ? el.value : "";
      };
      switch (type) {
        case "url":
        case "social":
          return val("url") || "https://example.com";
        case "text":
          return val("text") || "Sample text";
        case "phone":
          return "tel:" + (val("phone") || "+10000000000");
        case "email":
          return "mailto:" + (val("email") || "someone@example.com");
        case "whatsapp":
          return "https://wa.me/" + (val("phone") || "10000000000");
        case "wifi":
          return `WIFI:T:${val("encryption") || "WPA"};S:${val("ssid") || "MyNetwork"};P:${val("password") || ""};;`;
        case "vcard":
        case "business_card":
          return `BEGIN:VCARD\nFN:${val("name") || "Jane Doe"}\nEND:VCARD`;
        default:
          return "QRMaster Pro";
      }
    }

    function render() {
      const fg = (form.elements["fg_color"] || {}).value || "#000000";
      const bg = (form.elements["bg_color"] || {}).value || "#FFFFFF";
      previewBox.innerHTML = "";
      qr = new QRCode(previewBox, {
        text: currentPayloadGuess(),
        width: 220,
        height: 220,
        colorDark: fg,
        colorLight: bg,
      });
    }

    form.addEventListener("input", render);
    form.addEventListener("change", render);
    render();
  }
});
