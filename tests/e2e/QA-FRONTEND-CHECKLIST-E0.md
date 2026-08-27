# Checklist QA (Frontend) — E0 scaffold

**Destinatário:** QA (Frontend) humano  
**Épico / TaskList:** E0 / TL-E0 (`US003`, `US006`)  
**Escopo:** smoke manual mínimo — **sem** critérios visuais de produto / contrato visual.

Pré-requisito de ambiente (obrigatório):

```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
cd frontend
nvm use          # Node 24.x conforme .nvmrc
npm install      # se ainda não instalou
```

---

## Item 1 — Dev server sobe

| Campo | Conteúdo |
| :--- | :--- |
| Local | `frontend/` |
| Ação | Com nvm ativo: `npm run dev` |
| Resultado esperado | Terminal indica servidor Vite; URL típica `http://localhost:5173` (ou porta anunciada) sem erro de crash |
| Falha | Processo encerra com erro, ou não imprime URL de acesso |

---

## Item 2 — Placeholder visível no browser

| Campo | Conteúdo |
| :--- | :--- |
| Local | Abrir a URL do `npm run dev` no browser (Chrome/Chromium preferencial) |
| Ação | Observar a página inicial (sem login / sem rotas de produto) |
| Resultado esperado | Título/heading **Emotions Diary** visível; texto indicando scaffold E0 / product UI later |
| Falha | Página em branco persistente, erro de build no browser, ou ausência do heading **Emotions Diary** |

---

## Fora de escopo neste Épico

- Layout/tema de produto, responsividade detalhada, i18n, microfone, revisão emocional, admin.
- Validação de CI Actions remoto.

## Reporte

Registrar no chat: **pass** ou **fail** por item (1 e 2), com screenshot opcional se fail.
