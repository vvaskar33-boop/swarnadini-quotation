# ERP-Style SaaS CRM Platform Blueprint (Production-Ready)

## 0) Product Vision and Scope

A multi-tenant, ERP-style CRM SaaS platform for Admin, Sales, and Accounts teams with:
- end-to-end lead-to-cash operations (excluding billing generation),
- real-time collaboration,
- AI copilot (ChatGPT + Claude unified routing),
- automation engine (visual workflows),
- enterprise integrations (Tally Prime, WhatsApp, Email),
- cloud-native deployment and scale.

---

## 1) Phase-Wise Execution Plan (Delivery Roadmap)

## Phase 1 — Foundation (Weeks 1-3)
1. Monorepo setup (Turborepo + pnpm).
2. Core services bootstrapped:
   - API Gateway (NestJS)
   - Auth Service (OTP + sessions)
   - CRM Core Service (Leads/Customers/Sales/Accounts)
3. PostgreSQL + Prisma + migration strategy.
4. Tenant isolation model implemented.
5. RBAC guards and permission matrix.
6. Frontend shell (Next.js App Router + Tailwind + design system).
7. CI/CD baseline + Docker local stack.

## Phase 2 — CRM Core Modules (Weeks 4-8)
1. Lead Management (capture, pipeline, scoring placeholders).
2. Customer 360 profiles and interaction timelines.
3. Sales quotations and conversion funnel.
4. Accounts tracking (debtors/creditors/collections/follow-ups).
5. Dashboard widgets with materialized aggregates.
6. CSV/JSON import/export + PDF generation.

## Phase 3 — Real-Time + Automation (Weeks 9-12)
1. Socket.io gateway for live events.
2. Redis + BullMQ job orchestration.
3. Workflow engine v1 (Trigger → Condition → Action DSL).
4. Visual workflow builder (React Flow based).
5. Notification bus (email/WhatsApp/in-app).

## Phase 4 — AI Intelligence Layer (Weeks 13-16)
1. Unified AI Orchestrator (OpenAI + Anthropic connectors).
2. Prompt template registry per module.
3. Lead conversion prediction model (feature engineering + training pipeline).
4. Sales forecast service + recommendation engine.
5. AI assistant in dashboard with secure tool calling.

## Phase 5 — Integrations + Hardening (Weeks 17-20)
1. Tally Prime sync adapters and ledger mapping.
2. WhatsApp provider adapter (Meta/Twilio abstraction).
3. Email sync (IMAP/SMTP/API providers).
4. Performance testing, pentesting, observability hardening.
5. Multi-region readiness and DR strategy.

## Phase 6 — Enterprise Readiness (Weeks 21-24)
1. SLA/SLO setup, runbooks, on-call readiness.
2. Audit logging, data retention policies, legal compliance.
3. Tenant provisioning automation.
4. Feature flags and staged rollout.
5. GA launch checklist.

---

## 2) System Architecture

## 2.1 High-Level Architecture

- **Frontend App (Next.js):** dashboard UI, workflow builder, analytics, AI copilot chat.
- **API Gateway (NestJS):** auth validation, tenant context, rate limiting, request routing.
- **Domain Services (NestJS microservices-ready):**
  - Auth Service
  - CRM Service
  - Workflow Service
  - Integration Service
  - AI Service
  - Report Service
- **Data Layer:** PostgreSQL (OLTP), Redis (cache + queues), S3 (files), optional ClickHouse/BigQuery later for heavy BI.
- **Async Layer:** BullMQ queues per domain.
- **Realtime Layer:** Socket.io + Redis adapter for horizontal scaling.
- **Observability:** OpenTelemetry + Prometheus + Grafana + centralized logs.

## 2.2 Tenancy Isolation Pattern

Recommended: **shared DB, shared schema, tenant_id everywhere** with strict guards.
- Every table includes `tenant_id`.
- Composite indexes start with tenant_id for query locality.
- Query middleware auto-injects tenant filters.
- Background jobs carry `tenant_id` in payload and idempotency key.
- Optional enterprise upgrade path: dedicated DB per tenant.

## 2.3 Service Boundaries (Low-Level)

1. **auth-service**
   - OTP issue/verify
   - session tokens (JWT access + rotating refresh)
   - MFA ready
2. **crm-service**
   - leads, customers, interactions, quotations, payments follow-ups
3. **workflow-service**
   - workflow definitions (graph)
   - trigger dispatcher
   - action executor
4. **ai-service**
   - provider routing (OpenAI/Claude)
   - prompt safety and PII redaction
   - prediction APIs
5. **integration-service**
   - Tally mapper
   - WhatsApp/email channels
6. **report-service**
   - analytics aggregation and scheduled reports

---

## 3) RBAC and Permission Model

## Roles

1. **Admin**
   - Full tenant control: users, roles, workflows, integrations, reports, exports.
2. **Sales Team**
   - Leads/customers/quotations/follow-ups access.
   - No finance configuration and no user management.
3. **Accounts Team**
   - Debtors/creditors/collections/follow-ups/reconciliation exports.
   - Read access to related customer/sales context.

## Permission Keys (examples)

- `tenant.manage`
- `users.manage`
- `leads.read|write|assign`
- `customers.read|write`
- `sales.quotation.create|approve`
- `accounts.debtor.read|write`
- `workflow.manage|execute`
- `ai.assistant.use|admin`
- `integration.tally.sync|integration.whatsapp.send|integration.email.send`
- `reports.read|reports.export`

Implement as DB-driven policies + NestJS guards + UI capability map.

---

## 4) Database Schema (PostgreSQL + Prisma)

## 4.1 Core Entity Tables

- `tenants`
- `users`
- `roles`
- `permissions`
- `role_permissions`
- `user_roles`
- `auth_otps`
- `sessions`

- `leads`
- `lead_stages`
- `lead_stage_history`
- `lead_scores`
- `lead_assignments`

- `customers`
- `customer_contacts`
- `interactions`

- `quotations`
- `quotation_items`
- `follow_ups`
- `sales_conversions`

- `account_ledgers`
- `debtors`
- `creditors`
- `collections`
- `payment_followups`

- `workflows`
- `workflow_versions`
- `workflow_nodes`
- `workflow_edges`
- `workflow_runs`
- `workflow_run_logs`

- `ai_requests`
- `ai_suggestions`
- `predictions`

- `integrations`
- `integration_sync_jobs`
- `messages`
- `email_threads`

- `files`
- `audit_logs`
- `webhooks`

## 4.2 Important Columns and Indexes

### Example: leads
- `id (uuid pk)`
- `tenant_id (uuid not null)`
- `source`, `name`, `email`, `phone`, `company`
- `stage_id`
- `owner_user_id`
- `status` (new/contacted/qualified/lost/won)
- `score_current` (decimal)
- `meta_json` (jsonb)
- `created_at`, `updated_at`

Indexes:
- `(tenant_id, created_at desc)`
- `(tenant_id, stage_id)`
- `(tenant_id, owner_user_id, status)`
- GIN on `meta_json`

### Example: workflow_runs
- `(tenant_id, workflow_id, started_at desc)`
- `(tenant_id, status, started_at desc)`
- unique idempotency `(tenant_id, dedupe_key)`

### Example: audit_logs
- `(tenant_id, entity_type, entity_id, created_at desc)`
- partition by month for high volume.

## 4.3 Prisma Model Snippet (illustrative)

```prisma
model Lead {
  id           String   @id @default(uuid())
  tenantId     String
  name         String
  email        String?
  phone        String?
  company      String?
  stageId      String?
  ownerUserId  String?
  status       LeadStatus @default(NEW)
  scoreCurrent Decimal?  @db.Decimal(5,2)
  metaJson     Json?
  createdAt    DateTime @default(now())
  updatedAt    DateTime @updatedAt

  tenant       Tenant   @relation(fields: [tenantId], references: [id])

  @@index([tenantId, createdAt(sort: Desc)])
  @@index([tenantId, stageId])
  @@index([tenantId, ownerUserId, status])
}
```

---

## 5) API Design (REST-first, event-driven)

Base path: `/api/v1`

## 5.1 Auth
- `POST /auth/otp/request`
- `POST /auth/otp/verify`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`

## 5.2 Leads
- `GET /leads`
- `POST /leads`
- `GET /leads/:id`
- `PATCH /leads/:id`
- `POST /leads/:id/assign`
- `POST /leads/:id/stage`
- `POST /leads/:id/score/recompute`

## 5.3 Customers
- `GET /customers`
- `POST /customers`
- `GET /customers/:id`
- `POST /customers/:id/interactions`

## 5.4 Sales
- `POST /quotations`
- `GET /quotations`
- `POST /quotations/:id/send`
- `POST /quotations/:id/convert`

## 5.5 Accounts
- `GET /accounts/debtors`
- `GET /accounts/creditors`
- `POST /accounts/collections`
- `POST /accounts/payment-followups`

## 5.6 Workflows
- `GET /workflows`
- `POST /workflows`
- `POST /workflows/:id/publish`
- `POST /workflows/:id/test-run`
- `GET /workflow-runs`

## 5.7 AI
- `POST /ai/chat`
- `POST /ai/generate/followup`
- `POST /ai/generate/email`
- `GET /ai/predictions/lead-conversion`
- `GET /ai/predictions/sales-forecast`

## 5.8 Integrations
- `POST /integrations/tally/sync`
- `POST /integrations/whatsapp/send`
- `POST /integrations/email/send`
- `POST /integrations/import`
- `GET /integrations/export?format=csv|json|pdf`

## 5.9 Realtime Events (Socket.io)
- `lead.created`
- `lead.updated`
- `workflow.run.status`
- `collection.reminder.due`
- `dashboard.metric.updated`

---

## 6) Frontend Architecture (Next.js + Tailwind)

## 6.1 App Sections
- `/auth/*` OTP login
- `/dashboard`
- `/leads`
- `/customers`
- `/sales/quotations`
- `/accounts/debtors`, `/accounts/creditors`, `/accounts/collections`
- `/automation/workflows` (builder + runs)
- `/reports`
- `/settings/users`, `/settings/roles`, `/settings/integrations`
- `/assistant` (global AI copilot panel)

## 6.2 Component Strategy
- `@repo/ui`: shared primitives (table, form, modal, timeline, kanban, chart cards).
- feature modules with co-located hooks and components.
- React Query for server state.
- Zustand/Redux Toolkit for local workflow-canvas and ephemeral UI states.
- Socket hooks for realtime updates.

## 6.3 UX Rules
- optimistic UI on lead updates.
- skeleton loading and retry toasts.
- keyboard-first productivity (command palette).
- responsive breakpoints for tablet/phone sales usage.

---

## 7) Backend Architecture (NestJS)

## 7.1 Modules
- `AuthModule`
- `TenantModule`
- `UserModule`
- `LeadModule`
- `CustomerModule`
- `SalesModule`
- `AccountsModule`
- `WorkflowModule`
- `AIModule`
- `IntegrationModule`
- `ReportingModule`
- `NotificationModule`
- `AuditModule`

## 7.2 Cross-Cutting
- RequestContext middleware: tenant_id, user_id, role claims.
- Global validation + serialization interceptors.
- PolicyGuard + Permission decorator.
- Outbox table + worker for reliable event publishing.
- Idempotency middleware for mutating APIs.

## 7.3 Queue Topology (BullMQ)
- `notifications.queue`
- `workflow.queue`
- `ai.queue`
- `integration.queue`
- `reports.queue`
- dead-letter queue policy per queue.

---

## 8) Automation Engine (Visual Workflow Builder)

## 8.1 Graph DSL
Node types:
- Trigger nodes: `lead.created`, `payment.overdue`, `followup.due`
- Condition nodes: field checks, amount threshold, time windows, AI classification
- Action nodes: assign owner, send WhatsApp/email, create follow-up, webhook post

Workflow JSON (versioned):
```json
{
  "version": 3,
  "trigger": {"event": "lead.created"},
  "nodes": [
    {"id": "c1", "type": "condition", "expr": "lead.source == 'website'"},
    {"id": "a1", "type": "action", "action": "assign_owner", "params": {"strategy": "round_robin"}},
    {"id": "a2", "type": "action", "action": "send_whatsapp", "params": {"template": "welcome_lead"}}
  ],
  "edges": [
    {"from": "trigger", "to": "c1"},
    {"from": "c1", "to": "a1", "when": "true"},
    {"from": "a1", "to": "a2"}
  ]
}
```

## 8.2 Execution Engine Rules
- Compile workflow graph into execution plan DAG.
- Persist run states after each node.
- Retry transient failures with exponential backoff.
- Compensating actions for critical multi-step chains.
- Full audit trail and replay mode.

---

## 9) AI System Design (ChatGPT + Claude Unified)

## 9.1 AI Orchestrator
- Provider abstraction:
  - `OpenAIProvider`
  - `AnthropicProvider`
- Policy router chooses provider by task class, latency SLO, cost cap.
- Fallback chain: OpenAI → Claude (or reverse) on timeout/error.

## 9.2 AI Use Cases
1. **Assistant Chat**: grounded on tenant CRM data via tool-calling.
2. **Content generation**: follow-up text, email drafts, report summaries.
3. **Predictive models**:
   - lead conversion probability score
   - sales forecast by week/month
4. **Next-best-action** ranking.

## 9.3 AI Safety & Governance
- PII masking before external LLM calls.
- prompt/version registry.
- response moderation and guardrails.
- model usage audit (`ai_requests` table).

---

## 10) Integrations

## 10.1 Tally Prime
- JSON mapper layer with configurable field maps.
- Sync entities: ledger, debtors, creditors, vouchers (if needed later).
- Scheduled and manual sync.
- Conflict resolution policy: source priority + checksum.

## 10.2 WhatsApp
- Abstract provider interface (`sendMessage`, `sendTemplate`, `getStatus`).
- Template management and localization.
- Delivery receipts into interaction timeline.

## 10.3 Email
- SMTP/API provider abstraction.
- Threading by message-id.
- Bounce/unsubscribe handling.

## 10.4 Import/Export
- CSV/JSON bulk import with async validation.
- PDF export via server-side rendering templates.

---

## 11) Complete Monorepo Folder Structure

```txt
crm-saas/
  apps/
    frontend/
      src/
        app/
          (auth)/
            login/page.tsx
            verify-otp/page.tsx
          dashboard/page.tsx
          leads/
            page.tsx
            [id]/page.tsx
          customers/
            page.tsx
            [id]/page.tsx
          sales/
            quotations/page.tsx
          accounts/
            debtors/page.tsx
            creditors/page.tsx
            collections/page.tsx
          automation/
            workflows/page.tsx
            workflows/[id]/builder/page.tsx
            workflow-runs/page.tsx
          reports/page.tsx
          assistant/page.tsx
          settings/
            users/page.tsx
            roles/page.tsx
            integrations/page.tsx
        components/
          layout/
          charts/
          leads/
          customers/
          workflows/
          assistant/
        hooks/
        lib/
          api-client.ts
          socket-client.ts
          auth.ts
        styles/
      public/
      next.config.js
      tailwind.config.ts
      package.json

    api-gateway/
      src/
        main.ts
        app.module.ts
        common/
          guards/
          interceptors/
          decorators/
          middleware/
        modules/
          auth/
          leads/
          customers/
          sales/
          accounts/
          workflows/
          ai/
          integrations/
          reports/
      prisma/
      package.json

    worker/
      src/
        main.ts
        queues/
          workflow.processor.ts
          ai.processor.ts
          notifications.processor.ts
          integration.processor.ts
          reports.processor.ts
      package.json

  services/
    auth-service/
    crm-service/
    workflow-service/
    ai-service/
    integration-service/
    reporting-service/

  packages/
    ui/
      src/
        components/
        theme/
      package.json

    utils/
      src/
        dates.ts
        money.ts
        validators.ts
      package.json

    config/
      eslint/
      typescript/
      prettier/

    db/
      prisma/
        schema.prisma
        migrations/
      src/
        client.ts
        seed.ts
      package.json

    services/
      notification/
      pdf/
      storage/

    ai/
      src/
        orchestrator/
          ai-orchestrator.ts
          provider-router.ts
        providers/
          openai.provider.ts
          anthropic.provider.ts
        prompts/
          followup.prompt.ts
          report.prompt.ts
        predictors/
          lead-score.service.ts
          sales-forecast.service.ts
      package.json

    workflow/
      src/
        dsl/
          schema.ts
          compiler.ts
        engine/
          executor.ts
          actions/
          conditions/
        validators/
      package.json

    integration/
      src/
        tally/
          mapper.ts
          sync.service.ts
        whatsapp/
          provider.interface.ts
          twilio.provider.ts
          meta.provider.ts
        email/
          smtp.provider.ts
          api.provider.ts
      package.json

  infra/
    docker/
      Dockerfile.frontend
      Dockerfile.api
      Dockerfile.worker
    k8s/
      base/
      overlays/
    terraform/
      modules/
      envs/
    monitoring/
      prometheus/
      grafana/

  scripts/
    bootstrap.sh
    migrate.sh
    seed.sh

  docs/
    architecture.md
    api-spec.yaml
    runbooks/

  .github/
    workflows/
      ci.yml
      cd.yml

  package.json
  pnpm-workspace.yaml
  turbo.json
  README.md
```

---

## 12) Sample Production-Grade Code Snippets

## 12.1 OTP Authentication (NestJS)

```ts
// auth.controller.ts
@Post('otp/request')
async requestOtp(@Body() dto: RequestOtpDto) {
  return this.authService.requestOtp(dto.tenantSlug, dto.channel, dto.identifier);
}

@Post('otp/verify')
async verifyOtp(@Body() dto: VerifyOtpDto) {
  return this.authService.verifyOtpAndIssueSession(dto);
}
```

```ts
// auth.service.ts
async requestOtp(tenantSlug: string, channel: 'email' | 'phone', identifier: string) {
  const tenant = await this.tenantRepo.findBySlug(tenantSlug);
  const code = this.otpGenerator.numeric(6);
  const codeHash = await this.hashService.hash(code);

  await this.otpRepo.create({
    tenantId: tenant.id,
    channel,
    identifier,
    codeHash,
    expiresAt: addMinutes(new Date(), 5),
    attempts: 0,
  });

  await this.notificationService.sendOtp(channel, identifier, code);
  return { success: true, retryAfterSec: 30 };
}

async verifyOtpAndIssueSession(dto: VerifyOtpDto) {
  const otp = await this.otpRepo.findLatestValid(dto.tenantId, dto.channel, dto.identifier);
  if (!otp) throw new UnauthorizedException('Invalid OTP');

  const ok = await this.hashService.compare(dto.code, otp.codeHash);
  if (!ok) {
    await this.otpRepo.incrementAttempts(otp.id);
    throw new UnauthorizedException('Invalid OTP');
  }

  const user = await this.userRepo.findOrCreateByIdentifier(dto.tenantId, dto.identifier);
  const tokens = await this.tokenService.issuePair(user, dto.tenantId);
  await this.sessionRepo.createRotatingSession(user.id, dto.tenantId, tokens.refreshToken);
  return { user, ...tokens };
}
```

## 12.2 Lead Module (NestJS + Prisma)

```ts
// lead.service.ts
async createLead(ctx: RequestContext, dto: CreateLeadDto) {
  const lead = await this.prisma.lead.create({
    data: {
      tenantId: ctx.tenantId,
      name: dto.name,
      email: dto.email,
      phone: dto.phone,
      source: dto.source,
      stageId: dto.stageId,
      ownerUserId: dto.ownerUserId,
      metaJson: dto.meta,
    },
  });

  await this.eventBus.publish('lead.created', {
    tenantId: ctx.tenantId,
    leadId: lead.id,
    actorUserId: ctx.userId,
  });

  return lead;
}
```

## 12.3 Workflow Engine Basic Executor

```ts
// executor.ts
export class WorkflowExecutor {
  constructor(private readonly registry: ActionRegistry) {}

  async execute(run: WorkflowRun, graph: CompiledWorkflow, input: any) {
    const ctx = { tenantId: run.tenantId, runId: run.id, input, vars: {} as Record<string, any> };

    for (const step of graph.topologicallySortedSteps) {
      if (step.kind === 'condition') {
        const pass = evaluateExpression(step.expr, ctx);
        ctx.vars[step.id] = pass;
        continue;
      }

      if (step.kind === 'action') {
        const action = this.registry.get(step.action);
        await action.execute({ ctx, params: step.params });
      }
    }
  }
}
```

---

## 13) Security, Compliance, and Reliability Checklist

- JWT short-lived access + rotating refresh tokens.
- OTP brute-force protection + IP/device throttling.
- Row-level tenant scoping in every query.
- At-rest encryption for sensitive fields.
- Audit log for all critical actions.
- S3 pre-signed URLs + malware scanning pipeline.
- Backup policy: PITR enabled for PostgreSQL.
- DR: RPO < 15 min, RTO < 1 hour target.
- SLOs: API p95 < 300ms for core reads.

---

## 14) Deployment Blueprint

## Environments
- `dev`, `staging`, `prod` with isolated infra.

## Containers
- frontend, api-gateway, worker, optional service pods.

## CI/CD
1. Lint + unit tests + schema validation.
2. Build artifacts + Docker images.
3. Run migrations (gated + backup check).
4. Progressive deployment (canary).
5. Post-deploy smoke tests.

---

## 15) What to Build First (MVP → Scale Path)

MVP order:
1. Auth + tenant + RBAC
2. Leads + customers + quotations
3. Accounts tracking
4. Workflow engine v1 + notifications
5. Dashboard metrics
6. AI assistant generation features
7. Predictive models and deep integrations

This sequence delivers immediate business value while preserving architecture for unicorn-scale expansion.
