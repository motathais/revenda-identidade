# Revenda de Veículos | Serviço de Identidade

Microsserviço responsável pelo **cadastro e pela autenticação dos compradores** da plataforma de revenda de veículos. Ele é o único responsável pelos dados pessoais dos clientes e emite os tokens de acesso que os demais serviços utilizam para identificar quem está fazendo cada requisição.

Este repositório faz parte de uma solução com três repositórios independentes.

| Repositório | Responsabilidade |
|---|---|
| **revenda-identidade** | Cadastro, login e emissão de tokens |
| [revenda-vendas](https://github.com/motathais/revenda-vendas) | Veículos, compras e efetivação |
| [revenda-plataforma](https://github.com/motathais/revenda-plataforma) | Ponto de entrada, ambiente completo, teste ponta a ponta e documentação geral |

## O que é

Com o objetivo de proporcionar a segregação entre os demais serviços e para que os dados de clientes fiquem apartados dos dados transacionais das vendas, este serviço possui repositório, banco de dados, imagem, pipeline e namespace Kubernetes próprios.

A identidade foi implementada de forma **personalizada** como serviço próprio para que não haja depedencia de contas externas.  O serviço emite tokens JWT RS256 e publica a chave pública em JWKS, no mesmo formato desses provedores. O serviço de vendas valida os tokens soemnte com essa chave pública, o que mantém o isolamento e permite migração para um provedor externo futuramente.

O serviço de vendas não acessa este banco nem recebe dados pessoais. Ele só valida a assinatura dos tokens usando a chave pública que este serviço publica.

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| POST | `/identidade/cadastro` | público | Cadastra um comprador (nome, e-mail, CPF, senha, telefone) |
| POST | `/identidade/login` | público | Autentica e devolve o token JWT |
| GET | `/identidade/perfil` | autenticado | Dados do usuário logado, com CPF mascarado |
| GET | `/identidade/.well-known/jwks.json` | público | Chave pública para validação dos tokens |
| GET | `/identidade/saude/vivo` e `/identidade/saude/pronto` | público | Saúde do processo e do banco |

Documentação Swagger: `/identidade/docs`.

## Como foi implementado

### Regras de negócio

* O **CPF é obrigatório e validado** pelos dígitos verificadores, e não pode se repetir. O e-mail também é único e normalizado para minúsculas.
* A **senha** precisa ter de 8 a 72 bytes, com letras e números, e é guardada com **bcrypt**.
* Existem dois papéis. `COMPRADOR` é o comprador, criado pela API pública. `ADMINISTRADOR` é a equipe da revenda, e o primeiro administrador é criado na subida do serviço a partir de `ADMIN_EMAIL` e `ADMIN_SENHA`. Não existe rota pública que crie administrador.

### Token de acesso

O token é um JWT assinado com **RS256**. Ele leva apenas o identificador do usuário (`sub`), o papel (`papel`), o emissor, a audiência, as datas e um identificador único (`jti`). Nenhum dado pessoal entra no token, para que o conteúdo não possa ser lido. A chave pública fica disponível no endpoint JWKS, e assim o serviço de vendas valida os tokens sem conhecer nenhum segredo.

### Arquitetura

O código segue Clean Architecture, com as dependências sempre apontando para o domínio.

```
src/identidade/
├── dominio/            Entidade Usuario, objetos de valor (Email, Cpf, Papel, PoliticaSenha) e erros
├── aplicacao/          Casos de uso (CadastrarComprador, AutenticarUsuario, ObterPerfil,
│                       GarantirAdministrador) e portas (UnidadeDeTrabalho, GeradorHashSenha, ServicoToken, Relogio)
├── adaptadores/
│   ├── http/           FastAPI: rotas, esquemas, erros padronizados, autenticação
│   ├── persistencia/   SQLAlchemy: modelo, repositório, unidade de trabalho
│   └── seguranca/      bcrypt e JWT RS256 com JWKS
├── infraestrutura/     Configuração, carga da chave e raiz de composição
└── principal.py        Criação da aplicação
```

O domínio não importa FastAPI nem SQLAlchemy. Os casos de uso dependem só das portas, que nos testes unitários são trocadas por implementações em memória.

### Tecnologias

Python 3.12, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 16, PyJWT, bcrypt, pytest e ruff. A imagem Docker é construída em dois estágios e roda com usuário sem privilégios.

### Configuração

| Variável | Padrão | Descrição |
|---|---|---|
| `AMBIENTE` | `desenvolvimento` | `desenvolvimento`, `teste` ou `producao` |
| `URL_BANCO` | `sqlite:///./identidade.db` | Conexão com o banco |
| `CHAVE_PRIVADA_JWT` ou `ARQUIVO_CHAVE_PRIVADA_JWT` | vazio | Chave RSA em PEM. Obrigatória em produção. Fora dela, uma chave temporária é gerada |
| `JWT_EMISSOR` / `JWT_AUDIENCIA` | `revenda-identidade` / `revenda-api` | Emissor e audiência dos tokens |
| `JWT_VALIDADE_SEGUNDOS` | `3600` | Validade do token |
| `ADMIN_EMAIL` / `ADMIN_SENHA` | vazio | Administrador criado na subida |
| `RODADAS_BCRYPT` | `12` | Custo do hash de senha |

## Como usar localmente

### Só este serviço

```bash
python3 -m venv .venv && source .venv/bin/activate
make instalar
make executar    # aplica as migrações em SQLite e sobe em http://localhost:8001
```

Abra http://localhost:8001/identidade/docs. Para criar o administrador nesse modo, exporte `ADMIN_EMAIL` e `ADMIN_SENHA` antes do `make executar`.

### A plataforma completa

Para subir este serviço junto com o serviço de vendas, os bancos e o ponto de entrada, clone os três repositórios lado a lado e siga o README do [revenda-plataforma](https://github.com/motathais/revenda-plataforma).

```
revenda/
├── revenda-identidade/
├── revenda-vendas/
└── revenda-plataforma/
```

## Como testar

```bash
make verificar   # ruff (estilo e formatação)
make testar      # 50 testes unitários e de integração, com cobertura
```

* Os **testes unitários** cobrem objetos de valor, casos de uso, emissão e validação de JWT, carga da chave e bcrypt.
* Os **testes de integração** sobem a aplicação FastAPI completa com banco SQLite em memória e exercitam cadastro, login, perfil, JWKS, erros e saúde.
* O **fluxo ponta a ponta** com o serviço de vendas fica no repositório da plataforma e roda automaticamente no CI deste repositório.

## CI/CD e Pull Requests

Toda mudança entra por Pull Request. A `main` é protegida e só aceita merge com os checks verdes e uma revisão aprovada.

| Workflow | Quando roda | O que faz |
|---|---|---|
| `ci.yml` | Em cada Pull Request | Qualidade e testes com cobertura mínima de 85%, migrações em PostgreSQL real, build e verificação de saúde da imagem, teste ponta a ponta da plataforma com docker compose e implantação completa em Kubernetes (kind) seguida do teste ponta a ponta no cluster |
| `cd.yml` | No merge para a `main` | Reexecuta o CI, publica a imagem em `ghcr.io/<dono>/revenda-identidade` com a tag do commit, aplica o Secret e os manifests deste serviço no cluster de produção e roda o teste ponta a ponta no endereço público |

Os dois últimos jobs do CI baixam o serviço de vendas e o repositório da plataforma. Assim, uma mudança neste serviço que quebre a integração é barrada no próprio PR. 

### Kubernetes

Os manifests em `implantacao/k8s` criam o namespace `revenda-identidade`, o banco (StatefulSet com volume persistente), o serviço (Deployment com 2 réplicas, probes, migração em initContainer e contêiner sem privilégios) e as NetworkPolicies. O banco só aceita conexões do próprio serviço, e o serviço só aceita tráfego do ponto de entrada e do namespace de vendas. O ambiente `kind` serve para o ambiente local e para o CI. O ambiente `producao` usa a imagem do GHCR e adiciona escala automática por CPU.

## Estrutura do repositório

```
.
├── src/identidade/                 Código do serviço
├── testes/                         Testes unitários e de integração
├── migracoes/                      Migrações do banco (Alembic)
├── implantacao/k8s/                Manifests Kubernetes (base e ambientes kind e producao)
├── scripts/criar-segredos-k8s.sh   Criação do Secret fora do repositório
├── .github/                        CI, CD, template de PR, CODEOWNERS e Dependabot
├── Dockerfile
├── Makefile
└── pyproject.toml
```
