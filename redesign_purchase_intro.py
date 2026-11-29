from pathlib import Path
import re

p = Path("buyer-purchase.html")
html = p.read_text(encoding="utf-8")

old = '''  <header class="heading">
    <div class="eyebrow">A more considered way to buy</div>
    <h1>Your property. Your next move.</h1>
    <p>Review the property, understand the pricing and choose how you want to proceed.</p>
  </header>'''

new = '''  <header class="heading purchase-intro">
    <div class="intro-copy">
      <span class="eyebrow"><i></i> A MORE CONSIDERED WAY TO BUY</span>
      <h1>Your property.<br><span>Your next move.</span></h1>
      <p>Every detail matters when choosing a home. Explore the property, understand its value, and take the next step on your terms.</p>
    </div>
    <div class="intro-mark" aria-hidden="true">
      <span class="mark-number">01</span>
      <span class="mark-rule"></span>
      <span class="mark-caption">THE BUYER<br>EXPERIENCE</span>
    </div>
  </header>'''

if old not in html:
    raise SystemExit("Expected heading markup not found. No changes made.")

html = html.replace(old, new, 1)

css = """
/* PREMIUM PURCHASE INTRO */
.purchase-intro {
  position: relative;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 32px;
  overflow: hidden;
  isolation: isolate;
  margin: 28px 0 34px;
  padding: clamp(30px, 5vw, 58px) clamp(26px, 5vw, 62px);
  min-height: 260px;
  border: 1px solid rgba(197, 168, 117, .28);
  border-radius: 22px;
  background:
    radial-gradient(ellipse at 88% 12%, rgba(197, 168, 117, .17), transparent 34%),
    linear-gradient(112deg, #26392e 0%, #344b3b 58%, #405642 100%);
  color: #fffefa;
  box-shadow: 0 18px 42px rgba(36, 53, 43, .13);
}
.purchase-intro::before {
  content: "";
  position: absolute;
  z-index: -1;
  width: 310px;
  height: 310px;
  right: 7%;
  top: -205px;
  border: 1px solid rgba(197, 168, 117, .2);
  border-radius: 50%;
  box-shadow: 0 0 0 28px rgba(197,168,117,.035), 0 0 0 58px rgba(197,168,117,.025);
}
.purchase-intro .intro-copy {
  max-width: 720px;
}
.purchase-intro .eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 11px;
  margin-bottom: 22px;
  color: #d4bd91;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: .2em;
}
.purchase-intro .eyebrow i {
  display: inline-block;
  width: 25px;
  height: 1px;
  background: #c5a875;
}
.purchase-intro h1 {
  margin: 0;
  color: #fffefa;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(38px, 5.2vw, 66px);
  font-weight: 400;
  line-height: 1.06;
  letter-spacing: -.045em;
}
.purchase-intro h1 span {
  color: #d5bd91;
  font-style: italic;
}
.purchase-intro p {
  max-width: 560px;
  margin: 20px 0 0;
  color: rgba(255,254,250,.76);
  font-size: 14px;
  line-height: 1.85;
}
.purchase-intro .intro-mark {
  display: flex;
  flex: 0 0 auto;
  flex-direction: column;
  align-items: flex-end;
  gap: 13px;
  padding-bottom: 5px;
  color: #d5bd91;
}
.purchase-intro .mark-number {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 52px;
  line-height: 1;
  opacity: .9;
}
.purchase-intro .mark-rule {
  width: 62px;
  height: 1px;
  background: rgba(213,189,145,.65);
}
.purchase-intro .mark-caption {
  color: rgba(255,254,250,.58);
  font-size: 9px;
  font-weight: 700;
  letter-spacing: .18em;
  line-height: 1.7;
  text-align: right;
}
@media (max-width: 640px) {
  .purchase-intro {
    min-height: 0;
    margin: 18px 0 24px;
    padding: 30px 24px 32px;
    border-radius: 17px;
  }
  .purchase-intro .intro-mark {
    display: none;
  }
  .purchase-intro .eyebrow {
    margin-bottom: 17px;
    font-size: 9px;
  }
  .purchase-intro h1 {
    font-size: clamp(38px, 10vw, 52px);
  }
  .purchase-intro p {
    margin-top: 15px;
    font-size: 13px;
  }
}
"""

if "/* PREMIUM PURCHASE INTRO */" in html:
    raise SystemExit("Intro CSS already exists. No changes made.")

if "</style>" not in html:
    raise SystemExit("Could not find the page style block. No changes made.")

html = html.replace("</style>", css + "\n</style>", 1)
p.write_text(html, encoding="utf-8")
print("Purchase intro redesigned.")
