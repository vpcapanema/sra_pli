# SRA - Sistema de Relatórios de Atividades

## Documento Explicativo

---

## Propósito Principal

O **SRA (Sistema de Relatórios de Atividades)** é uma plataforma web interna desenvolvida para o contrato **PLI/SP-2050** (SEMIL/DER-SP) do consórcio Concremat-Transplan. Seu objetivo principal é **automatizar a confecção dos Relatórios Técnicos Mensais D20**, transformando um processo manual e propenso a erros em um fluxo semi-automatizado, controlado e padronizado.

### Problema Resolvido

Anteriormente, a produção dos relatórios mensais exigia:

- Edição manual de documentos Word complexos
- Cópia e colagem repetitiva de seções inteiras entre meses
- Risco de inconsistência na formatação e numeração
- Dificuldade em rastrear responsáveis e status de cada seção
- Processo manual de consolidação de contribuições de múltiplos autores
- Controle manual de prazos e notificações

### Solução Proposta

O SRA automatiza:

- **Clonagem inteligente** do relatório do mês anterior como base
- **Atualização incremental automática** de dados que seguem padrão mensal (períodos, medições)
- **Coleta distribuída** de conteúdo por autores especializados via upload de DOCX
- **Governança centralizada** pelo coordenador com conferência e ajustes
- **Exportação padronizada** para DOCX com formatação idêntica ao modelo original
- **Ciclo de notificações** automatizado para controle de prazos
- **Rastreabilidade completa** de todas as mutações e entregas

---

## Fluxo Simplificado do Processo Geral

### 1. Clonagem do Relatório Base (Mês Anterior)

O ciclo mensal inicia com a **abertura de período**, que cria automaticamente um novo relatório D20 clonando o relatório base escolhido:

- **Fonte**: Último relatório `finalizado` (padrão) ou relatório específico selecionado pelo coordenador
- **O que é clonado**:
  - Estrutura completa de seções e subseções
  - Blocos de conteúdo (texto, lista, figura, tabela)
  - Figuras e imagens armazenadas
  - Atribuições de responsáveis por seção
- **Ajustes automáticos realizados**:
  - Código do relatório (ex: D20-15 → D20-16)
  - Período de referência (incremento mensal)
  - Número da medição
  - Remapeamento de referências internas `[[REF:]]`
- **Status inicial**: `aberto` (permitindo edições)

**Implementação**: Função `abrir_periodo()` em `app/notificacoes/service.py`, acionada via cron job ou manualmente pela governança.

---

### 2. Atualização Automática de Informações Incrementais

O sistema calcula automaticamente os dados que seguem padrão mensal, eliminando erro humano:

#### Período de Referência

- **Exemplo prático**:
  - Período anterior: 11/03/2026 a 10/04/2026
  - Período atual (calculado): 11/04/2026 a 10/05/2026
- **Lógica**: Função `periodo_referente_para_data()` em `app/notificacoes/ciclo_params.py` avança exatamente um mês mantendo a mesma lógica de dias

#### Dados Incrementais Atualizados Automaticamente

- **Código D20**: Incremento sequencial (D20-N → D20-(N+1))
- **Número da medição**: Incremento baseado em parâmetros configurados
- **Mês de referência**: Atualizado para o mês corrente
- **Texto do período**: Substituição em toda a estrutura clonada
- **Referências cruzadas**: Remapeamento de marcadores `[[REF:tipo|id]]` para manter integridade

#### Seção 1 (Apresentação) - Atualização Especial

Quando criado a partir de DOCX entregue, a Seção 1 é atualizada automaticamente com:

- Contrato/projeto padrão PLI
- Código D20 atualizado
- Número da medição atualizado
- Período atualizado
- Medições realizadas recalculadas
- Prazo corrido atualizado
- Status de acompanhamento atualizado
- Preservação do callout visual da apresentação

---

### 3. Disponibilização para Autores (Upload de Conteúdo)

Após a abertura do período, os autores recebem notificação e acesso para inserir suas atividades:

#### Acesso e Permissões

- **Autores**: Acesso restrito às seções sob sua responsabilidade
- **Coordenadores**: Acesso a todas as seções para gestão
- **Admins**: Acesso completo ao sistema

#### Upload de Documento DOCX

- **Modelos canônicos**: Disponíveis em `/modelos-word-importacao` (arquivos `.dotx` por seção)
- **Importação assistida**: Upload de DOCX/TXT é analisado e convertido em blocos estruturados
- **Revisão humana antes da persistência**: O autor revisa o conteúdo importado antes de confirmar
- **Tipos de bloco suportados**:
  - `texto`: parágrafos com suporte a headings simples
  - `lista`: listas numeradas e com marcadores
  - `figura`: imagens com legenda e fonte
  - `tabela`: tabelas tabulares com legenda e fonte

#### Interface de Edição

- **Página**: `/relatorios/{id}/secoes/{sid}/upload-conteudo`
- **Editor WYSIWYG**: Quill 2 (CDN jsDelivr) para edição rich text
- **Preview HTML A4**: Visualização em tempo real no padrão do contrato
- **Confirmação de bloco**: Autores podem "bloquear" blocos para indicar conclusão
- **Contagem automática**: Figuras e tabelas são numeradas automaticamente por seção

#### Fluxo de Trabalho do Autor

1. Recebe e-mail de notificação com link direto para sua seção
2. Baixa modelo `.dotx` canônico da seção (opcional)
3. Prepara conteúdo offline no Word seguindo o modelo
4. Faz upload do DOCX na interface do SRA
5. Revisa o conteúdo importado (blocos sugeridos)
6. Ajusta manualmente se necessário via editor
7. Confirma/bloqueia blocos para indicar conclusão
8. Status da entrega avança automaticamente para `enviado` quando todos os blocos estão bloqueados

---

### 4. Conferência e Ajustes pelo Coordenador

O coordenador atua como gatekeeper da qualidade e consistência do relatório:

#### Painel de Governança

- **Rota**: `/governanca-relatorio`
- **Funcionalidades**:
  - Edição de parâmetros do ciclo de notificações
  - Monitoramento de status de todas as entregas
  - Execução manual de jobs (abertura, notificações, lembretes)
  - Acompanhamento em linguagem operacional (relatório aberto, envio solicitado, entrega confirmada, visualização detectada)
  - Modal com situação detalhada por autor

#### Validação e Revisão

- **Rota**: `/relatorios/{id}/validacao-revisao`
- **Seção 1 - Sumário**:
  - Árvore de seções com responsáveis e cores indicando status
  - Checagens parciais por seção
  - Iframe de pré-visualização completa
  - Dock de aprovação/reprovação
  - Notas internas por seção
- **Seção 2 - Revisão Linguística**:
  - Workspace com árvore à esquerda (cores por blocos/checagens globais)
  - Painel direito com fita Pré-visualização | Editor de blocos
  - Revisão linguística PT-BR (ortografia, gramática, estilo)
  - Mapa seção ↔ responsável
  - Categorias 2.1 e fechamento 2.2

#### Ações do Coordenador

- **Alterar status de entrega**: `notificado` → `aguardando_envio` → `enviado` → `validado`
- **Reprovar entrega com motivo**: Devolve ao autor com justificativa obrigatória
- **Reenviar manualmente**: Nova notificação tipo `manual`
- **Aprovar blocos em lote**: Ação em lote para acelerar validação
- **Editar blocos diretamente**: Coordenador pode editar qualquer bloco (mesmo bloqueado) em status `em_revisao`

#### Revisão Editorial

- **Rota**: `/relatorios/{id}/revisao-edicao`
- **Workspace dedicado**: Edição inline em folhas A4 simuladas
- **Editor lazy por bloco**: Quill 2 instanciado ao receber foco
- **Auto-save**: Debounce ~900ms por bloco
- **Revisão linguística**: Botão "Revisar" sublinha trechos por categoria
- **Aceitar/ignorar sugestões**: Dock interativo para correções

---

### 5. Finalização e Exportação para DOCX

Após validação completa, o relatório é finalizado e exportado:

#### Finalização

- **Status**: `aberto` → `em_revisao` → `finalizado`
- **Bloqueio**: Relatório `finalizado` bloqueia mutações estruturais
- **Ação**: Apenas admin/coordenador podem alterar status

#### Exportação DOCX

- **Rota**: `/relatorios/{id}/exportar?formato=docx&escopo=...`
- **Escopos disponíveis**:
  - `inteiro`: Todas as seções
  - `selecionadas`: Apenas seções selecionadas
  - `importadas`: Apenas seções com blocos de origem `upload`
- **Implementação**: `app/docx_render.py` usando `python-docx`

#### Fidelidade Visual ao Original

O DOCX exportado mantém formatação idêntica ao modelo canônico:

- **Fonte**: Verdana 10pt no corpo
- **Parágrafos**: Justificados
- **Listas**: Indent 1.27cm, marcadores adequados
- **Headings**: Azul-marinho (estilo do contrato)
- **Captions**: 9pt bold com 'Fonte:' 8.5pt
- **Tabelas**: Cabeçalho 8.8pt bold
- **Blocos título**: Heading 2 12pt
- **Estrutura**: Mesma hierarquia de seções e numeração

#### Preview HTML A4

- **Rota**: `/relatorios/{id}/preview`
- **Template**: `app/templates/pdf/relatorio.html`
- **Funcionalidade**: Renderização em navegador de folhas A4 com cabeçalho/rodapé
- **Uso**: Validação visual antes da exportação final
- **Nota**: PDF via WeasyPrint está desativado em produção para economizar recursos

---

## Ciclo de Notificações Mensais (Automatizado)

O sistema possui um ciclo completo de notificações para controle de prazos:

### Tipos de Notificação

1. **Abertura**: Mensagem inicial informando autores do novo período
2. **Lembrete**: Lembretes automáticos em dias configurados
3. **Última chamada**: Aviso final próximo ao prazo
4. **Manual**: Disparado sob demanda pelo coordenador

### Disparo Automático

- **Cron jobs**: `POST /admin/cron/...` com token `X-Cron-Token`
- **Pontos de entrada**:
  - `abrir_periodo`: Cria relatório do mês corrente
  - `notificar_autores_abertura`: Mensagem 1 para autores
  - `enviar_lembretes`: Mensagem 2 (lembrete/última chamada)
  - `retry_falhas`: Reenvia falhas dos últimos 7 dias

### Rastreamento

- **Tabela `NotificacaoEnvio`**: Audit trail completo de cada envio
- **Webhook SendGrid**: Eventos `delivered`, `open`, `bounce` atualizam status
- **Visualização detectada**: Evento `open` aparece na UI como "Visualização detectada"

---

## Resumo do Fluxo End-to-End

```text
┌─────────────────────────────────────────────────────────────────┐
│ 1. ABERTURA DO PERÍODO (Coordenador ou Cron)                    │
│    - Clona relatório base (mês anterior)                        │
│    - Atualiza período automaticamente (ex: 11/03→11/04)         │
│    - Atualiza código D20, medição, referências                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. NOTIFICAÇÃO DE ABERTURA (Automático)                         │
│    - Autores recebem e-mail com link para suas seções          │
│    - Status entrega: notificado                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. COLETA DE CONTEÚDO (Autores)                                  │
│    - Download modelo .dotx canônico (opcional)                   │
│    - Preparação offline no Word                                  │
│    - Upload DOCX na interface                                    │
│    - Revisão do conteúdo importado                               │
│    - Ajustes via editor WYSIWYG                                  │
│    - Confirmação/bloqueio de blocos                              │
│    - Status entrega: enviado (quando todos blocos bloqueados)   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ 4. LEMBRETES E ÚLTIMA CHAMADA (Automático)                       │
│    - Autores que não enviaram recebem lembretes                 │
│    - Status entrega: aguardando_envio                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ 5. VALIDAÇÃO E REVISÃO (Coordenador)                              │
│    - Conferência de conteúdo por seção                           │
│    - Checagens estruturais globais                              │
│    - Revisão linguística (ortografia/gramática/estilo)           │
│    - Aprovação/reprovação com motivo                             │
│    - Ajustes diretos via revisão editorial                       │
│    - Status entrega: validado                                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ 6. FINALIZAÇÃO (Coordenador/Admin)                               │
│    - Status relatório: finalizado                                │
│    - Bloqueio de mutações estruturais                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ 7. EXPORTAÇÃO DOCX (Coordenador/Admin)                            │
│    - Seleção de escopo (inteiro/selecionadas/importadas)        │
│    - Geração de DOCX com formatação idêntica ao original        │
│    - Download para coleta de assinaturas                         │
└─────────────────────────────────────────────────────────────────┘
```

---

## Stack Tecnológico

- **Backend**: FastAPI + SQLAlchemy 2 + PostgreSQL
- **Frontend**: HTML + Jinja2 (sem React)
- **Preview**: HTML A4 renderizado em navegador
- **Exportação**: DOCX via `python-docx`
- **Autenticação**: Sessão assinada + bcrypt
- **E-mail**: SendGrid (envio + webhook de eventos)
- **Deploy**: Docker + Render
- **Cron**: Jobs externos (cron-job.org) ou CLI

---

## Arquivos Chave

- `app/main.py`: Entrada FastAPI, middlewares, rotas
- `app/models.py`: Modelo ORM (User, Relatorio, Secao, Bloco, Figura)
- `app/notificacoes/service.py`: Lógica do ciclo mensal
- `app/docx_render.py`: Geração DOCX com fidelidade visual
- `app/templates/pdf/relatorio.html`: Template visual canônico
- `app/routes/`: Rotas HTTP (páginas, API, notificações)

---

## Conclusão

O SRA transforma um processo manual e fragmentado em um fluxo automatizado, controlado e rastreável. A clonagem inteligente do mês anterior combinada com atualizações incrementais automáticas elimina erro humano em dados repetitivos. A coleta distribuída via upload de DOCX permite que autores especializados trabalhem offline, enquanto a governança centralizada garante consistência e qualidade. A exportação final com fidelidade visual ao modelo original produz um documento pronto para assinaturas, sem necessidade de ajustes manuais de formatação.
