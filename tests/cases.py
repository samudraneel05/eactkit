"""Shared probe inputs: the exact texts that were fed to EactMaker
(tools.planet-casio.com/EactMaker) to produce the reference files in
tests/fixtures/<fmt>/. Any change here invalidates the fixtures.

    python3 tests/verify.py      # byte-compare all fixtures
    python3 -m unittest discover -s tests -v
"""

CHARS = list(" !\"#$%&'()*,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]_`abcdefghijklmnopqrstuvwxyz{|}~")
CHARS += list("×÷±≠≈≤≥<>^°√∛πθ∞∫∑∏ΣΠΔ∂∇∈∉∋∌⊂⊃⊄⊆⊇∪∩∧∨¬⇒⇔⇐⇑⇓→←↔↑↓↗↘↖↙∠⊥∥~∝%‰″′ℵ")
CHARS += list("⁰¹²³⁴⁵⁶⁷⁸⁹ⁿˣ⁻₀₁₂₃₄₅₆₇₈₉₊₋ₐₑₒₓₙᵢ")
CHARS += list("αβγδεζηθικλμνξοπρςστυφχψωΓΔΘΛΞΠΣΦΧΨΩ")
CHARS += list("àâäáãåāéèêëěēîïíìôöóòõøōùûüúūçñýÿÀÂÄÁÅÉÈÊËÎÏÍÓÔÖØÒÙÛÜÚÇÑœæŒÆß")
CHARS += list("«»“”„‘’‚–—…•·∙∘⊗⊕⊙≅≡∼≪≫⌊⌋⌈⌉①②③④⑤∴∵∀∃∄∅ℕℤℚℝℂℓℏ¤£¥€¢℃℉©®™¡¿")
_seen = set()
CHARS = [c for c in CHARS if not (c in _seen or _seen.add(c))]

FUNCS = """AElig Aacute Abreve Acirc Agrave Alpha Aogon Aring Atilde Auml Beta Cacute Ccaron Ccedil Chi Circle DTriangle Dcaron Delta Diam Eacute Ecaron Ecirc Egrave Eogon Epsilon Eta Eth Euml Gamma Iacute Icirc Igrave Iota Iuml Kappa LRArr LTriangle Lambda Lstrok Mu Nacute Ncaron Ntilde Nu OElig Oacute Ocirc Odblac Ograve Omega Omicron Oslash Otilde Ouml Phi Pi Prime Psi RArr RTriangle Rcaron Rho Sacute Scaron Sigma Square Tau Tcaron Theta Thorn UDHarp UTriangle Uacute Ucirc Udblac Ugrave Upsilon Uring Uuml Xi Yacute Yuml Zacute Zcaron Zdot Zeta _0 _1 _2 _3 _4 _5 _6 _7 _8 _9 _A _B _C _D _E _F _G _H _I _J _K _L _M _N _O _P _Q _R _S _T _U _V _W _X _Y _Z _a _b _c _d _e _f _g _h _i _j _k _l _m _n _o _p _q _r _s _t _u _v _w _x _y _z aacute abreve acirc aelig agrave alpha angle aogon approx approxorimg aring asterisk atilde auml ballotX because beta bkCircle bkDiam bkSquare boldP boldX boldY bolde boldr bslash bullet cacute cap ccaron ccedil cent chi circ cong copy cup curren cyA cyBe cyChe cyDe cyE cyEf cyEl cyEm cyEn cyEr cyEs cyGhe cyI cyKa cyKha cyO cyPe cyShI cySha cyShcha cyShi cySoft cyTe cyTse cyU cyUkrYe cyUkrye cyVe cyYa cyYe cyYer cyYery cyYo cyYu cyZe cyZhe cya cybe cyche cyde cye cyef cyel cyem cyen cyer cyes cyghe cyi cyka cykha cyo cype cysha cyshcha cysoft cyte cytse cyu cyve cyya cyye cyyer cyyery cyyo cyyu cyze cyzhe dArr dcaron delta disp divide dots eacute ecaron ecirc egrave empty eogon epsilon equiv eta eth euml euro exist forall func gamma ge grave hookM hookn hyphen i iacute icirc iexcl igrave iint in infty int iota iquest iuml kappa lArr lBrace lLenti lambda laquo ldquo le lgComma lrHarp lsquo lstrok measuredangle minus mp mu nabla nacute ncaron ne neArr negB negEq negGE negGr negL negLE negLe negR ni not notequiv notin notni notparal notsub notsube notsup notsupe ntilde nu nwArr oacute ocirc odblac oelig ograve oint omega omicron ominus oplus ordf ordm oslash otilde otimes ouml paral partial pcirc perp phi pi plus pm pound prime prop psi rArr rBrace rLenti rTriangle raquo rcaron rdquo refMark reg retArr rho rightangle rsquo rwTriangle s10 sE sacute scaron scross seArr seCorner sect serifE serifG serifP serifT serifr sigma sigmaf slash spoint sqrt sslash ssquare sub sube subm1 submi subpl subs0 subs1 subs2 subsn sup sup0 sup1 sup2 sup3 sup4 sup5 sup6 sup7 sup8 sup9 supcircle supe supg supm supm1 supp supr supr3 supsquare supx swArr szlig tau tcaron therefore theta thorn tilde times uArr uacute ucirc udblac ugrave upsilon uring uuml vbar vee vline wedge xbar xcirc xi yacute ybar ycirc yen yuml zacute zcaron zdot zeta""".split()

CASES = [
    ("sample.g2e", "TEST",
     ["first line", "second line", "", "fourth line", "x=sqrt(2)+1/3", "last line"]),
    ("probe1.g2e", "PROBE1",
     ["+-×÷=≠≈≤≥<>^°√πθ∞∫∑ΣΠΔ∈∉∪∩→←↔↑↓∠~%′″"]),
    ("probe2.g2e", "PROBE2",
     ["àâäéèêëîïôöùûüçñÉÈÀÇμ", "\\\\frac{a}{b} \\\\sqrt{x} ^{2} _{n}"]),
    ("probe3.g2e", "PROBE3",
     ["|+|×|÷|≠|≈|≤|≥|^|°|√|π|θ|∞|∫|∑|Σ|Π|Δ|∈|∉|∪|∩|→|←|↔|↑|↓|∠|~|%|′|″|²|³|⇒|⇔|α|β|γ|ω|Ω|φ|λ|μ|σ|"]),
    ("probe_all.g2e", "PROBE", CHARS),
    ("markup1.g2e", "PROBE",
     ["x^2", "x^{2}", "^{2}", "x^", "^x", "a°b", "x^{2y}", "√x", "\\sqrt{x}",
      "\\frac{1}{2}", "_{n}", "x_{n}", "\\sum{i}{1}{n}{a}", "\\mat{a&b}{c&d}",
      "\\in;", "E=mc^{2}"]),
    ("markup2.g2e", "PROBE",
     ["_{0}", "_{1}", "_{2}", "_{9}", "_{a}", "_{b}", "_{x}", "_{+}", "_{-}",
      "_{(}", "_{)}", "\\int{0}{1}{x}", "\\bar{x}", "\\vec{v}", "|x|",
      "\\binom{n}{k}", "\\prod{i}{1}{n}{a}", "\\lim{x}{0}{a}", "\\log{2}",
      "\\sqrt3{x}", "\\root{3}{x}", "\\pi", "\\theta", "\\alpha", "\\leq;",
      "\\geq;", "\\neq;", "\\inf;", "\\times;", "\\div;", "f(x)=x^{2}+2x+1",
      "∛x", "\\e^{x}"]),
    ("markup3.g2e", "PROBE",
     ["_{ab}", "x^(2+3)", "^{\\sqrt{2}}", "2^{10}", "\\sum{i}{0}{n}{a_{i}}",
      "\\int{0}{\\infty}{f(x)}", "x_{n+1}", "\\in", "\\theta sans ;",
      "a^{b^{c}}", "_{(}", "_{A}"]),
    ("allfuncs.g2e", "PROBE", ["\\" + f + ";" for f in FUNCS]),
]
