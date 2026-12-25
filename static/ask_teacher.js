/* "Ask an experienced teacher" button under every finished AI answer. */
(function () {
  var GUESS = [
    [/8085|8086|microprocessor|assembly|addressing mode|interrupt/i, "Microprocessors"],
    [/8051|microcontroller|pic\b|arm cortex|avr/i, "Microcontrollers"],
    [/embedded|rtos|firmware/i, "Embedded Systems"],
    [/vlsi|cmos|mosfet layout|fabrication|inverter delay/i, "VLSI Design"],
    [/flip.?flop|multiplexer|decoder|k-?map|boolean|counter|register|gray code|logic gate/i, "Digital Electronics"],
    [/diode|bjt|transistor|rectifier|zener|fet|biasing/i, "Electronic Devices and Circuits"],
    [/op.?amp|amplifier|oscillator|feedback/i, "Analog Circuits"],
    [/laplace|fourier|z-?transform|convolution|nyquist|sampling|lti/i, "Signals and Systems"],
    [/\bdft\b|\bfft\b|fir filter|iir filter|dsp/i, "Digital Signal Processing"],
    [/thevenin|norton|mesh|nodal|two.?port|network theorem/i, "Network Analysis"],
    [/\bam\b|\bfm\b|modulation|demodulation/i, "Analog Communications"],
    [/pcm|qam|psk|fsk|ask\b|digital communication|entropy|shannon/i, "Digital Communications"],
    [/transfer function|root locus|bode|stability|pid|control system/i, "Control Systems"],
    [/maxwell|transmission line|smith chart|waveguide|poynting/i, "Electromagnetic Waves and Transmission Lines"],
    [/antenna|radiation pattern|propagation/i, "Antennas and Wave Propagation"],
    [/555 timer|ic 741|pll|adc|dac/i, "Linear and Digital IC Applications"],
    [/pipeline|cache|memory hierarchy|instruction set/i, "Computer Architecture and Organization"]
  ];
  function guess(t) { for (var i = 0; i < GUESS.length; i++) if (GUESS[i][0].test(t)) return GUESS[i][1]; return ""; }

  function questionFor(row) {
    var r = row.previousElementSibling;
    while (r) {
      if (r.classList && r.classList.contains("user")) { var b = r.querySelector(".bubble"); return b ? b.textContent.trim() : ""; }
      r = r.previousElementSibling;
    }
    return "";
  }
  function decorate(row) {
    if (row.getAttribute("data-at")) return;
    var bubble = row.querySelector(".bubble"); if (!bubble) return;
    var txt = bubble.textContent.trim();
    if (!txt || /^thinking\.\.\.$/i.test(txt) || txt.length < 20) return;
    row.setAttribute("data-at", "1");
    var bar = document.createElement("div");
    bar.className = "at-bar";
    bar.style.cssText = "margin-top:10px;padding-top:8px;border-top:1px dashed rgba(28,78,117,.25);font-size:13px;color:#3b627f;display:flex;gap:10px;align-items:center;flex-wrap:wrap";
    bar.innerHTML = '<span>Not clear yet?</span>';
    var b = document.createElement("button");
    b.type = "button"; b.textContent = "Ask an experienced teacher";
    b.style.cssText = "border:1px solid #2fa0c6;color:#1c4e75;background:#fff;border-radius:99px;padding:5px 14px;font:600 13px system-ui;cursor:pointer";
    b.onclick = function () {
      var q = questionFor(row);
      try { sessionStorage.setItem("devantra_doubt_ai", bubble.innerText.slice(0, 7000)); } catch (e) {}
      location.href = "/network?ask=" + encodeURIComponent(q.slice(0, 200)) + "&subject=" + encodeURIComponent(guess(q + " " + txt.slice(0, 300)));
    };
    bar.appendChild(b); bubble.appendChild(bar);
  }
  function scan() { document.querySelectorAll("#chat .message.assistant").forEach(decorate); }
  var t = null;
  function later() { clearTimeout(t); t = setTimeout(scan, 700); }
  function start() {
    var chat = document.getElementById("chat"); if (!chat) return;
    new MutationObserver(later).observe(chat, { childList: true, subtree: true, characterData: true });
    scan();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
