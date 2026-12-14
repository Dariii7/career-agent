import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(page_file, page_file.with_suffix(".tsx.fix_broken_imgs.bak"))

# Remove any broken/empty .png downloads if present
for bad_png in ("realistic-christmas-tree.png", "realistic-garland.png"):
    p = public_images_dir / bad_png
    if p.exists():
        p.unlink()

# ==============================================================================
# 1. GENERATE DETAILED REALISTIC CHRISTMAS TREE (LOCAL TRANSPARENT SVG)
# ==============================================================================
realistic_tree_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="460" height="580" viewBox="0 0 460 580" fill="none">
  <defs>
    <radialGradient id="treeBackGlow" cx="50%" cy="48%" r="48%">
      <stop offset="0%" stop-color="#fef3c7" stop-opacity="0.38"/>
      <stop offset="55%" stop-color="#d4af37" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#d4af37" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="spruceDeep" x1="120" y1="80" x2="340" y2="500" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#1e4638"/>
      <stop offset="55%" stop-color="#133328"/>
      <stop offset="100%" stop-color="#0b211a"/>
    </linearGradient>
    <linearGradient id="spruceMid" x1="130" y1="70" x2="330" y2="450" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#2d6350"/>
      <stop offset="60%" stop-color="#1c4738"/>
      <stop offset="100%" stop-color="#123026"/>
    </linearGradient>
    <linearGradient id="spruceTip" x1="150" y1="60" x2="310" y2="390" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#488770"/>
      <stop offset="100%" stop-color="#265746"/>
    </linearGradient>
    <linearGradient id="goldRibbon" x1="100" y1="120" x2="360" y2="480" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fef3c7"/>
      <stop offset="35%" stop-color="#e5b96b"/>
      <stop offset="70%" stop-color="#b88335"/>
      <stop offset="100%" stop-color="#fde68a"/>
    </linearGradient>
    <radialGradient id="rubyOrnament" cx="35%" cy="30%" r="65%">
      <stop offset="0%" stop-color="#fda4af"/>
      <stop offset="35%" stop-color="#be123c"/>
      <stop offset="100%" stop-color="#4c0519"/>
    </radialGradient>
    <radialGradient id="goldOrnament" cx="35%" cy="30%" r="65%">
      <stop offset="0%" stop-color="#fef9c3"/>
      <stop offset="40%" stop-color="#d97706"/>
      <stop offset="100%" stop-color="#78350f"/>
    </radialGradient>
    <radialGradient id="pearlOrnament" cx="35%" cy="30%" r="65%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="55%" stop-color="#e2e8f0"/>
      <stop offset="100%" stop-color="#94a3b8"/>
    </radialGradient>
    <radialGradient id="warmBulb" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="35%" stop-color="#fde68a" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- Warm Candlelight Halo Behind Tree -->
  <circle cx="230" cy="295" r="225" fill="url(#treeBackGlow)"/>

  <!-- Ground Shadow & Snow Cushion -->
  <ellipse cx="230" cy="542" rx="155" ry="18" fill="#0f172a" opacity="0.22"/>
  <ellipse cx="230" cy="538" rx="135" ry="14" fill="#f8fafc" opacity="0.9"/>

  <!-- Textured Bark Trunk -->
  <path d="M210 478H250L256 538H204L210 478Z" fill="#4a2c1d"/>
  <path d="M218 478V538M232 478V538M242 478V538" stroke="#2e190f" stroke-width="2" opacity="0.55"/>

  <!-- Tier 5 (Lowest Wide Evergreen Boughs with Jagged Pine Needles) -->
  <path d="M230 285L188 338L142 388L92 440L52 486L96 478L128 492L168 480L202 495L230 484L258 495L292 480L332 492L364 478L408 486L368 440L318 388L272 338L230 285Z" fill="url(#spruceDeep)"/>
  <path d="M230 295L162 384L98 464L142 468L182 458L230 472L278 458L318 468L362 464L298 384L230 295Z" fill="url(#spruceMid)"/>

  <!-- Tier 4 -->
  <path d="M230 225L186 282L134 342L84 398L126 392L164 406L202 394L230 406L258 394L296 406L334 392L376 398L326 342L274 282L230 225Z" fill="url(#spruceDeep)"/>
  <path d="M230 234L154 328L114 382L166 386L230 376L294 386L346 382L306 328L230 234Z" fill="url(#spruceMid)"/>

  <!-- Tier 3 -->
  <path d="M230 168L184 226L138 282L112 318L154 312L192 324L230 314L268 324L306 312L348 318L322 282L276 226L230 168Z" fill="url(#spruceDeep)"/>
  <path d="M230 176L164 264L138 302L192 304L230 296L268 304L322 302L296 264L230 176Z" fill="url(#spruceTip)"/>

  <!-- Tier 2 -->
  <path d="M230 116L188 172L144 228L182 224L212 234L230 226L248 234L278 224L316 228L272 172L230 116Z" fill="url(#spruceDeep)"/>
  <path d="M230 124L172 206L206 214L230 208L254 214L288 206L230 124Z" fill="url(#spruceTip)"/>

  <!-- Tier 1 (Crown) -->
  <path d="M230 68L196 118L172 154L204 150L230 158L256 150L288 154L264 118L230 68Z" fill="url(#spruceTip)"/>

  <!-- Frost-Kissed Pine Tips -->
  <path d="M174 152L188 148M286 152L272 148M146 226L164 222M314 226L296 222M114 316L136 310M346 316L324 310M86 396L112 390M374 396L348 390M56 484L86 476M404 484L374 476" stroke="#e2e8f0" stroke-width="2" stroke-linecap="round" opacity="0.65"/>

  <!-- Sweeping Champagne-Gold Silk Ribbon Garlands -->
  <path d="M184 146C214 164 246 164 276 146" stroke="url(#goldRibbon)" stroke-width="4.5" stroke-linecap="round"/>
  <path d="M154 220C202 246 258 246 306 220" stroke="url(#goldRibbon)" stroke-width="5.5" stroke-linecap="round"/>
  <path d="M124 306C192 340 268 340 336 306" stroke="url(#goldRibbon)" stroke-width="6" stroke-linecap="round"/>
  <path d="M96 392C182 432 278 432 364 392" stroke="url(#goldRibbon)" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M72 474C172 518 288 518 388 474" stroke="url(#goldRibbon)" stroke-width="7" stroke-linecap="round"/>

  <!-- Glossy Ruby, Gold & Pearl Bauble Ornaments -->
  <circle cx="212" cy="136" r="7" fill="url(#rubyOrnament)"/>
  <circle cx="248" cy="142" r="6.5" fill="url(#goldOrnament)"/>

  <circle cx="186" cy="204" r="8.5" fill="url(#goldOrnament)"/>
  <circle cx="230" cy="196" r="9" fill="url(#rubyOrnament)"/>
  <circle cx="272" cy="208" r="8" fill="url(#pearlOrnament)"/>

  <circle cx="158" cy="284" r="10" fill="url(#rubyOrnament)"/>
  <circle cx="206" cy="274" r="9.5" fill="url(#pearlOrnament)"/>
  <circle cx="254" cy="282" r="10" fill="url(#goldOrnament)"/>
  <circle cx="298" cy="276" r="9" fill="url(#rubyOrnament)"/>

  <circle cx="132" cy="368" r="11" fill="url(#goldOrnament)"/>
  <circle cx="184" cy="358" r="11" fill="url(#rubyOrnament)"/>
  <circle cx="234" cy="372" r="10.5" fill="url(#pearlOrnament)"/>
  <circle cx="284" cy="356" r="11" fill="url(#goldOrnament)"/>
  <circle cx="332" cy="370" r="10.5" fill="url(#rubyOrnament)"/>

  <circle cx="104" cy="454" r="12" fill="url(#rubyOrnament)"/>
  <circle cx="162" cy="444" r="11.5" fill="url(#goldOrnament)"/>
  <circle cx="216" cy="458" r="12" fill="url(#rubyOrnament)"/>
  <circle cx="272" cy="446" r="11.5" fill="url(#pearlOrnament)"/>
  <circle cx="326" cy="456" r="12" fill="url(#goldOrnament)"/>
  <circle cx="372" cy="448" r="11" fill="url(#rubyOrnament)"/>

  <!-- Warm Fairy Light Glows -->
  <g>
    <circle cx="228" cy="116" r="11" fill="url(#warmBulb)"/><circle cx="228" cy="116" r="2.8" fill="#ffffff"/>
    <circle cx="172" cy="182" r="12" fill="url(#warmBulb)"/><circle cx="172" cy="182" r="3" fill="#ffffff"/>
    <circle cx="284" cy="186" r="12" fill="url(#warmBulb)"/><circle cx="284" cy="186" r="3" fill="#ffffff"/>
    <circle cx="142" cy="256" r="13" fill="url(#warmBulb)"/><circle cx="142" cy="256" r="3.2" fill="#ffffff"/>
    <circle cx="230" cy="248" r="13" fill="url(#warmBulb)"/><circle cx="230" cy="248" r="3.2" fill="#ffffff"/>
    <circle cx="314" cy="258" r="13" fill="url(#warmBulb)"/><circle cx="314" cy="258" r="3.2" fill="#ffffff"/>
    <circle cx="114" cy="340" r="14" fill="url(#warmBulb)"/><circle cx="114" cy="340" r="3.5" fill="#ffffff"/>
    <circle cx="208" cy="332" r="14" fill="url(#warmBulb)"/><circle cx="208" cy="332" r="3.5" fill="#ffffff"/>
    <circle cx="306" cy="336" r="14" fill="url(#warmBulb)"/><circle cx="306" cy="336" r="3.5" fill="#ffffff"/>
    <circle cx="86" cy="426" r="15" fill="url(#warmBulb)"/><circle cx="86" cy="426" r="3.8" fill="#ffffff"/>
    <circle cx="192" cy="420" r="15" fill="url(#warmBulb)"/><circle cx="192" cy="420" r="3.8" fill="#ffffff"/>
    <circle cx="298" cy="422" r="15" fill="url(#warmBulb)"/><circle cx="298" cy="422" r="3.8" fill="#ffffff"/>
    <circle cx="384" cy="428" r="15" fill="url(#warmBulb)"/><circle cx="384" cy="428" r="3.8" fill="#ffffff"/>
  </g>

  <!-- Radiant Golden Bethlehem Star Topper -->
  <circle cx="230" cy="44" r="30" fill="url(#warmBulb)"/>
  <path d="M230 14L237 35L258 37L241 50L247 71L230 58L213 71L219 50L202 37L223 35L230 14Z" fill="url(#goldRibbon)" stroke="#fef9c3" stroke-width="1.2"/>
  <circle cx="230" cy="44" r="5" fill="#ffffff"/>
</svg>
"""
(public_images_dir / "realistic-christmas-tree.svg").write_text(realistic_tree_svg, encoding="utf-8")

# ==============================================================================
# 2. GENERATE REALISTIC EVERGREEN & GOLD-BAUBLE GARLAND (LOCAL TRANSPARENT SVG)
# ==============================================================================
realistic_garland_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="800" height="110" viewBox="0 0 800 110" fill="none">
  <defs>
    <linearGradient id="garlandPineDark" x1="0" y1="0" x2="0" y2="90" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#14362a"/>
      <stop offset="100%" stop-color="#255443"/>
    </linearGradient>
    <linearGradient id="garlandPineLight" x1="0" y1="0" x2="0" y2="85" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#2e6953"/>
      <stop offset="100%" stop-color="#488a71"/>
    </linearGradient>
    <linearGradient id="garlandGoldRibbon" x1="0" y1="0" x2="800" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#d4af37"/>
      <stop offset="25%" stop-color="#fef3c7"/>
      <stop offset="50%" stop-color="#b88335"/>
      <stop offset="75%" stop-color="#fde68a"/>
      <stop offset="100%" stop-color="#d4af37"/>
    </linearGradient>
    <radialGradient id="gBaubleGold" cx="35%" cy="30%" r="65%">
      <stop offset="0%" stop-color="#fef9c3"/>
      <stop offset="45%" stop-color="#d97706"/>
      <stop offset="100%" stop-color="#78350f"/>
    </radialGradient>
    <radialGradient id="gBaubleRuby" cx="35%" cy="30%" r="65%">
      <stop offset="0%" stop-color="#fda4af"/>
      <stop offset="40%" stop-color="#be123c"/>
      <stop offset="100%" stop-color="#4c0519"/>
    </radialGradient>
    <radialGradient id="gFairyLight" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="40%" stop-color="#fde68a" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- Sweeping Evergreen Swag Base (Two Lush Draped Arcs) -->
  <path d="M-10 0H810V24C740 62 650 74 560 54C495 40 445 18 400 10C355 18 305 40 240 54C150 74 60 62 -10 24V0Z" fill="url(#garlandPineDark)"/>

  <!-- Layered Pine Needle Tufts & Fronds -->
  <path d="M0 18C45 48 95 66 145 68L135 54L168 68L162 52L198 66L194 48L228 60L226 42L262 52L264 34L298 42L304 24L338 30L350 14L400 12L450 14L462 30L496 24L502 42L536 34L538 52L574 42L572 60L606 48L602 66L638 52L632 68L665 54L655 68C705 66 755 48 800 18V0H0V18Z" fill="url(#garlandPineLight)"/>

  <!-- Frosted Pine Needle Highlights -->
  <path d="M72 44L92 52M148 58L170 62M232 50L254 46M314 28L334 24M466 24L486 28M546 46L568 50M630 62L652 58M708 52L728 44" stroke="#e2e8f0" stroke-width="1.8" stroke-linecap="round" opacity="0.65"/>

  <!-- Draped Champagne-Gold Silk Ribbon -->
  <path d="M0 14C95 62 215 68 320 26C355 12 380 8 400 8C420 8 445 12 480 26C585 68 705 62 800 14" stroke="url(#garlandGoldRibbon)" stroke-width="4.5" stroke-linecap="round" fill="none"/>

  <!-- Pinecones -->
  <ellipse cx="115" cy="48" rx="7" ry="11" transform="rotate(-22 115 48)" fill="#5c3a21"/>
  <ellipse cx="285" cy="36" rx="6.5" ry="10" transform="rotate(18 285 36)" fill="#5c3a21"/>
  <ellipse cx="515" cy="36" rx="6.5" ry="10" transform="rotate(-18 515 36)" fill="#5c3a21"/>
  <ellipse cx="685" cy="48" rx="7" ry="11" transform="rotate(22 685 48)" fill="#5c3a21"/>

  <!-- Hanging Gold & Ruby Ornaments -->
  <line x1="168" y1="54" x2="168" y2="74" stroke="#d4af37" stroke-width="1.4"/>
  <circle cx="168" cy="82" r="10" fill="url(#gBaubleGold)"/>

  <line x1="224" y1="50" x2="224" y2="68" stroke="#d4af37" stroke-width="1.4"/>
  <circle cx="224" cy="75" r="8.5" fill="url(#gBaubleRuby)"/>

  <line x1="400" y1="10" x2="400" y2="34" stroke="#d4af37" stroke-width="1.6"/>
  <circle cx="400" cy="44" r="11.5" fill="url(#gBaubleGold)"/>

  <line x1="576" y1="50" x2="576" y2="68" stroke="#d4af37" stroke-width="1.4"/>
  <circle cx="576" cy="75" r="8.5" fill="url(#gBaubleRuby)"/>

  <line x1="632" y1="54" x2="632" y2="74" stroke="#d4af37" stroke-width="1.4"/>
  <circle cx="632" cy="82" r="10" fill="url(#gBaubleGold)"/>

  <!-- Warm Twinkling Garland Fairy Lights -->
  <g>
    <circle cx="64" cy="34" r="11" fill="url(#gFairyLight)"/><circle cx="64" cy="34" r="2.8" fill="#ffffff"/>
    <circle cx="142" cy="52" r="12" fill="url(#gFairyLight)"/><circle cx="142" cy="52" r="3" fill="#ffffff"/>
    <circle cx="256" cy="42" r="11" fill="url(#gFairyLight)"/><circle cx="256" cy="42" r="2.8" fill="#ffffff"/>
    <circle cx="342" cy="18" r="11" fill="url(#gFairyLight)"/><circle cx="342" cy="18" r="2.8" fill="#ffffff"/>
    <circle cx="458" cy="18" r="11" fill="url(#gFairyLight)"/><circle cx="458" cy="18" r="2.8" fill="#ffffff"/>
    <circle cx="544" cy="42" r="11" fill="url(#gFairyLight)"/><circle cx="544" cy="42" r="2.8" fill="#ffffff"/>
    <circle cx="658" cy="52" r="12" fill="url(#gFairyLight)"/><circle cx="658" cy="52" r="3" fill="#ffffff"/>
    <circle cx="736" cy="34" r="11" fill="url(#gFairyLight)"/><circle cx="736" cy="34" r="2.8" fill="#ffffff"/>
  </g>
</svg>
"""
(public_images_dir / "realistic-garland.svg").write_text(realistic_garland_svg, encoding="utf-8")

# ==============================================================================
# 3. POINT FRONTEND/APP/PAGE.TSX TO LOCAL `.SVG` ASSETS (ZERO BROKEN IMAGES)
# ==============================================================================
code = page_file.read_text(encoding="utf-8")

code = code.replace(
    "https://clipart-library.com/image_gallery2/Christmas-Tree-Free-PNG-Image.png",
    "/images/realistic-christmas-tree.svg",
)
code = code.replace(
    "https://as2.ftcdn.net/jpg/05/30/58/39/1000_F_530583941_wL35Iktnu1JhPHyVuqSIA2mejQj5eGWN.jpg",
    "/images/realistic-garland.svg",
)
code = code.replace("/images/realistic-christmas-tree.png", "/images/realistic-christmas-tree.svg")
code = code.replace("/images/realistic-garland.png", "/images/realistic-garland.svg")
code = code.replace("mixBlendMode: 'multiply'", "mixBlendMode: 'normal'")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Local transparent realistic Christmas tree & evergreen garland SVGs generated and linked!")
