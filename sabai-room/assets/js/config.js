/* Sabai Room: the owner's settings. Change these, nothing else.
 * whatsapp — international number, digits only.  phone — for the "Call" buttons.
 * line     — LINE link (e.g. "https://line.me/ti/p/xxxx"). Empty: no LINE button.
 * prices   — baht, per person: { service: { minutes: price } }. Cards and booking read these. */
window.SABAI = {
  whatsapp: "66640146867",
  phone: "+66640146867",
  line: "",
  prices: {
    thai: { 60: 500, 90: 700, 120: 900 },
    oil:  { 60: 600, 90: 850, 120: 1100 },
    foot: { 60: 450, 90: 600 },
    neck: { 60: 500, 90: 700 }
  }
};
