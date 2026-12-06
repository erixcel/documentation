"""Formatea el feedback para Codex."""
DOCS = {"architecture": "estructura", "pages": "src/pages", "layouts": "src/pages",
        "components": "src/components", "services": "src/services",
        "functions": "src/functions", "interfaces": "src/interfaces",
        "enums": "src/enums", "guards": "src/guards", "routes": "src/routes",
        "templates": "src/components", "styles": "src/styles"}

def reason(kind, issues):
    more = f"\nIncumplimientos adicionales: {len(issues)-20}." if len(issues)>20 else ""
    return "\n".join(["Erixcel Angular — " + kind, *issues[:20],
                      "https://docs.erixcel.com/desarrollo/angular/" + DOCS[kind]]) + more
