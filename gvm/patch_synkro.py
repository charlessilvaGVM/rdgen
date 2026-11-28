"""SynkroRemote - ajustes de marca no código do cliente 1.4.9 (só roda quando appname == SynkroRemote).

Uso no workflow: python patch_synkro.py <pasta do código> flutter|sciter
  flutter = Windows 64 bits (roda DEPOIS do patch_cliente.py)    sciter = Windows 32 bits
Faz: tela Sobre própria, links -> synkroremote.com.br, azul #2563EB e textos sem o nome do programa de origem.
O aviso de direitos e a licença AGPL-3.0 continuam acessíveis em Sobre > "Licenças de software livre"
(a licença obriga a mantê-los). Cada trecho precisa casar; se o código mudar, o build falha aqui.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(errors="replace")  # o runner Windows pode ter console sem acentos
RAIZ = sys.argv[1]
MODO = sys.argv[2]
SITE = "https://synkroremote.com.br"
# 28/11/2026 (pedido do usuário): sem o endereço do repositório; o código-fonte é oferecido a quem pedir
FONTE = "Código-fonte disponível mediante solicitação pelo site synkroremote.com.br."
AGPL = "https://www.gnu.org/licenses/agpl-3.0.html"

PARAGRAFOS = [
    "O SynkroRemote é uma solução de acesso remoto e suporte técnico que permite conectar computadores "
    "de forma prática e eficiente.",
    "Desenvolvido para facilitar o atendimento técnico, o gerenciamento de dispositivos e a assistência "
    "à distância, oferecendo uma experiência simples e intuitiva.",
]
SUBTITULO = "Remote Access & Support"
LEMA = "Conecte. Controle. Resolva."
DIREITOS = "© SynkroRemote. Todos os direitos reservados."
AVISO = [
    "Este programa contém software livre, distribuído sob a licença GNU AGPL-3.0, sem garantias.",
    "Copyright © Purslane Tech Pte. Ltd. e colaboradores.",
    "Versão modificada para o SynkroRemote em 2026.",
]


def ler(arquivo):
    with open(os.path.join(RAIZ, arquivo), encoding="utf-8", newline="") as f:
        return f.read()


def gravar(arquivo, texto):
    with open(os.path.join(RAIZ, arquivo), "w", encoding="utf-8", newline="") as f:
        f.write(texto)


def falha(msg):
    sys.exit(f"::error::Synkro: {msg}")


def trocar_trecho(arquivo, inicio, fim, novo):
    """Troca o trecho que começa em `inicio` e vai até antes de `fim`."""
    t = ler(arquivo)
    if t.count(inicio) != 1:
        falha(f"{arquivo}: esperado 1x, achado {t.count(inicio)}x: {inicio!r}")
    i = t.index(inicio)
    j = t.find(fim, i + len(inicio))
    if j < 0:
        falha(f"{arquivo}: não achei o fim {fim!r}")
    if "\r\n" in t:
        novo = novo.replace("\n", "\r\n")
    gravar(arquivo, t[:i] + novo + t[j:])
    print(f"Synkro: ok {arquivo}: {inicio.strip()[:60]}")


def substituir(arquivos, padrao, novo, minimo, descricao):
    total = 0
    for caminho in arquivos:
        rel = os.path.relpath(caminho, RAIZ)
        t = ler(rel)
        t2, n = re.subn(padrao, novo, t)
        if n:
            gravar(rel, t2)
            total += n
    if total < minimo:
        falha(f"{descricao}: esperado pelo menos {minimo}, achado {total}")
    print(f"Synkro: ok {descricao}: {total}")


def arquivos(padrao):
    return glob.glob(os.path.join(RAIZ, padrao), recursive=True)


# links do programa de origem escritos entre aspas -> site da SynkroRemote
URL_ORIGEM = r"""(['"])https?://(?:(?:[\w-]+\.)*rustdesk\.com|github\.com/rustdesk/rustdesk)(?![\w.-])[^'"\s]*\1"""


def textos():
    """Traduções: links de ajuda e os textos que o programa não troca sozinho pelo nome do app."""
    lang = arquivos("src/lang/*.rs")
    substituir(lang, r'"https://rustdesk\.com[^"]*"', f'"{SITE}"', 1, "links nas traduções")
    substituir(lang, r'(\("upgrade_rustdesk_server_pro_to_\{\}_tip", ")([^"]*)',
               lambda m: m.group(1) + m.group(2).replace("RustDesk", "SynkroRemote"), 1, "aviso do servidor")


def flutter():
    codigo = arquivos("flutter/lib/**/*.dart")
    substituir(codigo, URL_ORIGEM, lambda m: f"{m.group(1)}{SITE}{m.group(1)}", 0, "links no programa")
    for antigo, novo in (("0xFF0071FF", "0xFF2563EB"), ("0x770071FF", "0x772563EB"),
                         ("0xAA0071FF", "0xAA2563EB"), ("0xFF2C8CFF", "0xFF2563EB")):
        substituir(codigo, "(?i)" + antigo, novo, 1, f"cor {antigo}")

    substituir(arquivos("flutter/lib/desktop/widgets/tabbar_widget.dart"), r'"RustDesk",', '"SynkroRemote",', 1, "título da janela")

    paragrafos = "".join(f"""              paragrafo('{p}'),\n""" for p in PARAGRAFOS)
    aviso = "\\n\\n".join(AVISO)
    sobre = """class _AboutState extends State<_About> {
  // SynkroRemote: tela Sobre propria
  void _licencas() {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Licenças de software livre'),
        content: SizedBox(
          width: 480,
          child: SelectionArea(
              child: Text(
                  '@AVISO@\\n\\n@FONTE@\\n\\nTexto da licença: @AGPL@')),
        ),
        actions: [
          TextButton(
              onPressed: () => Navigator.of(ctx).pop(), child: const Text('OK'))
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return futureBuilder(future: () async {
      final version = await bind.mainGetVersion();
      final fingerprint = await bind.mainGetFingerprint();
      return {'version': version, 'fingerprint': fingerprint};
    }(), hasData: (data) {
      final version = data['version'].toString();
      final fingerprint = data['fingerprint'].toString();
      const linkStyle = TextStyle(decoration: TextDecoration.underline);
      final escuro = Theme.of(context).brightness == Brightness.dark;
      final scrollController = ScrollController();
      Widget paragrafo(String texto, {TextStyle? style}) => SelectionArea(
          child: Text(texto, textAlign: TextAlign.center, style: style)
              .marginSymmetric(vertical: 6.0));
      return SingleChildScrollView(
        controller: scrollController,
        child: _Card(title: translate('About RustDesk'), children: [
          Column(
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              Image.asset(
                  escuro ? 'assets/logo_dark.png' : 'assets/logo_light.png',
                  width: 280),
              paragrafo('@SUBTITULO@',
                  style: const TextStyle(fontWeight: FontWeight.bold)),
@PARAGRAFOS@              paragrafo('@LEMA@',
                  style: const TextStyle(
                      color: Color(0xFF38BDF8),
                      fontStyle: FontStyle.italic,
                      fontSize: 16)),
              paragrafo('${translate('Version')} $version'),
              paragrafo('${translate('Fingerprint')}: $fingerprint'),
              paragrafo('@DIREITOS@'),
              InkWell(
                  onTap: () {
                    launchUrlString('@SITE@');
                  },
                  child: const Text('synkroremote.com.br', style: linkStyle)
                      .marginSymmetric(vertical: 4.0)),
              InkWell(
                  onTap: _licencas,
                  child: const Text('Licenças de software livre',
                          style: TextStyle(
                              fontSize: 11,
                              decoration: TextDecoration.underline))
                      .marginSymmetric(vertical: 4.0)),
            ],
          ).marginSymmetric(horizontal: _kContentHMargin)
        ]),
      );
    });
  }
}

"""
    for chave, valor in (("@AVISO@", aviso), ("@FONTE@", FONTE), ("@AGPL@", AGPL), ("@SUBTITULO@", SUBTITULO),
                         ("@PARAGRAFOS@", paragrafos), ("@LEMA@", LEMA), ("@DIREITOS@", DIREITOS), ("@SITE@", SITE)):
        sobre = sobre.replace(chave, valor)
    trocar_trecho("flutter/lib/desktop/pages/desktop_setting_page.dart",
                  "class _AboutState extends State<_About> {", "//#endregion", sobre)
    textos()


def entidades(texto):
    """HTML da interface Sciter: acentos como entidades (o arquivo .tis fica só em ASCII)."""
    return texto.replace("&", "&amp;").encode("ascii", "xmlcharrefreplace").decode("ascii")


def sciter():
    corpo = "".join(f"<p>{entidades(p)}</p>" for p in PARAGRAFOS)
    aviso = "<br />".join(entidades(a) for a in AVISO)
    sobre = f"""    function showAbout() {{
        var name = handler.get_app_name();
        msgbox("custom-nocancel-nook-hasclose", translate("About") + " " + name, "<div style='text-align: center'> \\
            <p style='font-weight: bold'>{entidades(SUBTITULO)}</p> \\
            {corpo} \\
            <p style='color: #38bdf8; font-style: italic'>{entidades(LEMA)}</p> \\
            <p>Vers&#227;o " + handler.get_version() + "</p> \\
            <p>Fingerprint: " + handler.get_fingerprint() + "</p> \\
            <p>{entidades(DIREITOS)}</p> \\
            <div .link .custom-event url='{SITE}'>synkroremote.com.br</div> \\
            <p style='font-size: 0.8em'>{aviso}</p> \\
            <p style='font-size: 0.8em'>{entidades(FONTE)}</p> \\
            <div .link .custom-event url='{AGPL}' style='font-size: 0.8em'>Texto da licen&#231;a AGPL-3.0</div> \\
        </div>", "", function(el) {{
            if (el && el.attributes) {{
                handler.open_url(el.attributes['url']);
            }};
        }}, 520, get_msgbox_width());
    }}

    """
    telas = arquivos("src/ui/*.tis")
    substituir(telas, URL_ORIGEM, lambda m: f"{m.group(1)}{SITE}{m.group(1)}", 3, "links na interface")
    trocar_trecho("src/ui/index.tis", "    function showAbout() {", "event click $(menu#config-options>li)", sobre)
    substituir(arquivos("src/ui/*.css"), r"(?i)#(0071ff|2c8cff)\b", "#2563EB", 1, "cor azul")
    # rodapé "Desenvolvido por ..." (no 64 bits o workflow já faz)
    substituir(arquivos("src/lang/*.rs"), r'(\("powered_by_me", "[^"]*)RustDesk', r"\1SynkroRemote", 1,
               "rodapé Desenvolvido por")
    textos()


{"flutter": flutter, "sciter": sciter}[MODO]()
print("Synkro: patch aplicado")
