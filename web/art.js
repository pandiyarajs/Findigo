// Original category illustrations. Colors and surfaces are illustrative, not evidence.
const palette = {
  Blue: ["#578dff", "#2854be", "#122759"],
  Black: ["#686d7d", "#303342", "#111421"],
  Brown: ["#df9d5e", "#a34d24", "#5d2619"],
  Green: ["#7dcead", "#299579", "#174644"],
  Yellow: ["#ffed8c", "#ffb225", "#ad5907"],
  Purple: ["#bda6ff", "#8460e3", "#422c7b"],
  Pink: ["#ffc3dd", "#e370a1", "#9f3b6d"],
  White: ["#fff", "#e5e8f1", "#9099a5"],
  Grey: ["#e1e5ef", "#969fac", "#454a5a"],
  Orange: ["#ffb362", "#f27723", "#a43e10"],
  Red: ["#ff8c74", "#de384b", "#71152b"],
};
const bg = {
  Backpack: "#dceaff",
  Headphones: "#ece6ff",
  Wallet: "#ffecd8",
  Keys: "#daf3ea",
  Bottle: "#d8f2f8",
  Umbrella: "#ffe3e9",
  Watch: "#ffecd2",
  Sunglasses: "#e9e4ff",
  Laptop: "#e2edfc",
  Phone: "#ffdfef",
};
const shapes = {
  Backpack: `<g transform="rotate(-10 110 89)">
 <path d="M84 60C30 26 44 137 65 149L83 137M146 57Q183 60 155 142" fill="none" stroke="var(--dark)" stroke-width="15"/>
 <path d="M92 40Q88 11 109 18Q120 21 122 39" fill="none" stroke="var(--dark)" stroke-width="9"/>
 <path d="M59 77Q61 29 105 29Q153 30 154 79L159 139Q161 157 138 161H78Q52 159 54 132Z" fill="var(--dark)"/>
 <path d="M70 81Q73 29 115 32Q153 31 160 84L164 137Q166 156 148 157L88 160Q66 159 66 142Z" fill="var(--main)"/>
 <path d="M76 91Q74 35 118 35Q154 38 154 88" fill="none" stroke="var(--dark)" stroke-width="4"/>
 <path d="M81 79Q85 39 117 40Q140 40 149 65" fill="none" stroke="var(--light)" stroke-width="2"/>
 <path d="M65 128L50 125 50 94Q61 99 70 97Z" fill="var(--mid)"/>
 <rect x="108" y="58" width="21" height="23" rx="4" fill="#eab174" transform="rotate(45 118 69)"/>
 <path d="M115 64v10m6-10v10" stroke="#8a512a" stroke-width="2" stroke-linecap="round"/>
 <rect x="82" y="96" width="76" height="58" rx="16" fill="var(--dark)"/>
 <rect x="86" y="93" width="74" height="57" rx="15" fill="var(--main)" stroke="var(--light)" stroke-width="1"/>
 <path d="M87 108h71" stroke="var(--dark)" stroke-width="4"/><path d="M98 108l-2 13M75 84l-3 12" stroke="#dce5f3" stroke-width="3" stroke-linecap="round"/>
 </g>`,
  Headphones: `<g transform="rotate(18 110 93)">
 <path d="M43 108V81C43-1 177-1 177 81V109" fill="none" stroke="var(--dark)" stroke-width="19"/>
 <path d="M44 98Q32 24 105 20Q182 20 177 96" stroke="var(--light)" stroke-width="5" fill="none"/>
 <path d="M55 63C61 19 158 15 166 65" stroke="var(--mid)" stroke-width="16" fill="none" stroke-linecap="round"/>
 ${[0, 1]
   .map(
     (i) => `<g transform="${i ? "translate(220 0) scale(-1 1)" : ""} rotate(-15 61 122)">
 <rect x="53" y="81" rx="19" width="33" height="75" fill="var(--dark)"/>
 <rect x="33" y="87" rx="17" width="35" height="66" fill="var(--main)" stroke="#141828" stroke-width="2"/>
 <rect x="28" y="91" rx="13" width="23" height="57" fill="var(--main)"/>
 <path d="M36 72l2 38" stroke="var(--light)" stroke-width="8" stroke-linecap="round"/>
 <circle cx="38" cy="112" r="6" fill="var(--mid)" stroke="#858593"/>
 </g>`,
   )
   .join("")}</g>`,
  Wallet: `<g transform="rotate(-14 110 90) skewY(3)">
 <rect x="37" y="27" width="145" height="111" rx="13" fill="var(--dark)"/>
 <path d="M55 43v-8h117v17M59 34v-6h96v8" fill="#83af94" stroke="#f8edce" stroke-width="3"/>
 <rect x="51" y="39" width="127" height="81" rx="7" fill="#556f99"/>
 <rect x="33" y="43" width="148" height="105" rx="13" fill="var(--main)" stroke="var(--dark)" stroke-width="3"/>
 <rect x="40" y="50" width="134" height="91" rx="9" fill="none" stroke="#ffdeae" stroke-width="1.6" stroke-dasharray="4 4"/>
 <path d="M47 51v92" stroke="var(--light)" stroke-width="2" opacity=".6"/>
 <rect x="130" y="79" width="58" height="36" rx="11" fill="var(--main)" stroke="var(--dark)" stroke-width="3"/>
 <circle cx="147" cy="97" r="8" fill="#f2c879" stroke="#784324" stroke-width="2"/><circle cx="145" cy="94" r="3" fill="#fff0ae"/>
 </g>`,
  Keys: `<g transform="rotate(9 110 90)">
 <g transform="rotate(42 101 68)">
 <path d="M88 79h23v75l-12 10-11-11 5-8-6-8 6-9-5-8Z" fill="url(#metalUID)" stroke="#60738b" stroke-width="2"/>
 <path d="M105 93v60" stroke="#78889d" stroke-width="3"/>
 <rect x="75" y="45" width="49" height="49" rx="13" fill="url(#metalUID)" stroke="#687789" stroke-width="2"/>
 <circle cx="99" cy="58" r="7" fill="#617185"/></g>
 <g transform="rotate(5 100 72)">
 <path d="M88 77h23v75l-11 12-12-9 5-10-6-7 7-11-6-8Z" fill="#e6aa47" stroke="#956620" stroke-width="2"/>
 <path d="M104 88v66" stroke="#ffdf91" stroke-width="5"/>
 <circle cx="100" cy="72" r="23" fill="#ffd97a" stroke="#b8863f" stroke-width="3"/>
 <circle cx="101" cy="61" r="7" fill="#83602c"/></g>
 <circle cx="121" cy="44" r="31" fill="none" stroke="#5a6c80" stroke-width="8"/>
 <circle cx="121" cy="43" r="31" fill="none" stroke="#e6ecf8" stroke-width="4"/>
 <g transform="rotate(17 153 91)">
 <path d="M153 54l14 23 27 4-19 19 4 28-26-13-25 13 4-28-19-19 28-4Z" stroke="var(--dark)" stroke-linejoin="round" stroke-width="6" fill="var(--main)"/>
 <circle cx="153" cy="70" r="5" fill="var(--dark)"/>
 <path d="M153 70l-13-22" stroke="#8797a8" stroke-width="6" stroke-linecap="round"/></g></g>`,
  Bottle: `<g transform="rotate(14 110 90)"><path d="M98 33Q86 5 118 13Q150 20 134 41" fill="none" stroke="var(--dark)" stroke-width="8"/>
 <rect x="83" y="27" width="55" height="26" fill="var(--dark)" rx="7"/><path d="M87 49h47q0 10 14 22v77q0 14-13 14H86q-13 0-13-14V71Q87 59 87 49" fill="var(--main)"/>
 <path d="M80 136h61" stroke="var(--dark)" stroke-width="3"/><path d="M88 75v43" stroke="white" stroke-opacity=".38" stroke-width="5" stroke-linecap="round"/></g>`,
  Umbrella: `<g transform="rotate(27 110 90)"><path d="M110 16v126q-3 32-27 9" stroke="#805036" stroke-width="8" stroke-linecap="round" fill="none"/><path d="M27 98Q30 28 110 25Q188 30 192 98Q174 81 151 98Q109 79 67 98Q46 81 27 98" fill="var(--main)"/><path d="M67 98Q66 48 110 25Q153 48 151 98Q110 79 67 98" fill="var(--mid)"/></g>`,
  Watch: `<g transform="rotate(23 110 90)"><rect x="84" y="9" width="52" height="162" rx="13" fill="var(--main)"/><rect x="61" y="40" width="98" height="99" rx="27" fill="#21273c" stroke="url(#metalUID)" stroke-width="7"/><path d="M110 59v30l21 11" fill="none" stroke="white" stroke-width="6" stroke-linecap="round"/><path d="M110 89L87 110" stroke="var(--light)" stroke-width="3"/></g>`,
  Sunglasses: `<g transform="rotate(-16 110 90)"><path d="M25 78L160 49Q180 49 179 66M195 78L69 48Q42 44 42 65" fill="none" stroke="var(--mid)" stroke-width="8"/><path d="M25 76Q60 68 100 78Q111 149 53 126Q25 121 25 76M120 78Q159 68 195 76Q195 121 166 126Q110 149 120 78M99 85Q110 77 122 85" fill="#26263c" stroke="var(--dark)" stroke-width="8" stroke-linejoin="round"/><path d="M58 79l-20 24M152 79l-22 29" stroke="white" stroke-opacity=".24" stroke-width="9"/></g>`,
  Laptop: `<g transform="rotate(-8 110 90)"><rect x="33" y="30" width="154" height="107" rx="8" fill="var(--main)" stroke="var(--dark)" stroke-width="3"/><path d="M12 133h196l-7 12H19Z" fill="var(--dark)"/><circle cx="110" cy="85" r="11" fill="white" opacity=".6"/></g>`,
  Phone: `<g transform="rotate(18 110 90)"><rect x="72" y="15" width="76" height="150" rx="17" fill="var(--main)" stroke="var(--dark)" stroke-width="4"/><rect x="79" y="23" width="35" height="39" rx="10" fill="var(--light)"/><circle cx="89" cy="35" r="7" fill="#161a2a"/><circle cx="103" cy="49" r="7" fill="#161a2a"/><circle cx="110" cy="98" r="10" fill="white" opacity=".5"/></g>`,
};
let sequence = 0;
function art(row) {
  const id = "pic" + ++sequence,
    [a, b, c] = palette[row.color] || palette.Blue;
  return `<div class="picture" style="background:${bg[row.kind]};--light:${a};--mid:${b};--dark:${c};--main:url(#${id})">
 <svg aria-hidden="true" viewBox="0 0 220 180">
 <defs><linearGradient id="${id}" x2=".84" y2=".85"><stop stop-color="${a}"/><stop offset=".58" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient>
 <linearGradient id="metal${id}"><stop stop-color="#7f8c9d"/><stop offset=".5" stop-color="#f1f5fa"/><stop offset="1" stop-color="#8794a4"/></linearGradient></defs>
 <ellipse cx="110" cy="165" rx="58" ry="6" fill="#293358" opacity=".10" style="filter:blur(3px)"/>
 <g style="filter:drop-shadow(1px 5px 3px #2c33532a)">${shapes[row.kind].replaceAll("UID", id)}</g></svg></div>`;
}
