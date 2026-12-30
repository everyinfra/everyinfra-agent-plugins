/**
 * EveryInfra 官方 TypeScript / JavaScript 客户端。
 *
 * 一把 Key、一个钱包，覆盖数据 / 数据 / 搜索三条付费线；充值过的账户还可以免费用 AI 接口。
 *
 * ```ts
 * import { EveryInfra } from "everyinfra";
 * const ei = new EveryInfra("YOUR_API_KEY");
 * const posts = await ei.data("xiaohongshu", "search", { keyword: "露营", limit: 20 });
 * const acct  = await ei.account();   // 余额（USD）、每分钟次数；只读、不计费
 * ```
 *
 * ## ⚠⚠ 默认超时 300 秒，这不是保守，是必须的
 *
 * 公网同步调用 **85 秒**内必回（超时回 `503 timeout`、不计费），
 * 服务端内部链路上限 280 秒。客户端超时低于服务端还在算的时间会出现最坏的一种情况：
 * **我们已经扣了费并且还在算，客户端先放弃了** —— 钱花了、结果拿不到，只能人工对账才发现。
 *
 * ⚠ **JS 侧这条比 Python 侧更容易踩**：`fetch` 默认**不超时**（一直等），
 * 于是很多人顺手套一个 `AbortSignal.timeout(30_000)`。30 秒对这个 API 是错的。
 * 真的不想等就用异步：`data(..., { mode: "async" })` 拿 `job_id`，再 `job()` / `waitJob()`。
 *
 * ## 重试策略：只重试确定不会重复扣费的那些
 *
 * `503 upstream_error` / `503 timeout` 契约明写**不计费**，重试安全。`429` 按限速退避。
 * **4xx 一律不重试** —— 参数错、余额不足、Key 无效，重试必然同样失败。
 * ⚠ 特别地 **`402 quota_exhausted` 不重试也不等待**：余额不足是要人去充值的，
 * 客户端傻等只会让调用方以为程序还在正常工作。
 * ⚠⚠ **结果未知的不重试**（抛 `OutcomeUnknown`）：`refund_outcome_unknown` /
 * `submission_outcome_unknown`，以及 POST 发出之后的断线 —— 那次调用可能已经执行并扣费。
 * 只有确定请求没发出去（连不上、DNS 失败）才自动重试。例外是 `data()`：每次调用都带 `Idempotency-Key`
 * （同步、异步都是；同一个 Key 24 小时内重发拿回第一次的响应、不再扣费），所以断线后可以安全重试；
 * `409 idempotency_in_progress`（第一次还在跑）按 `Retry-After` 等一会儿再拿。
 *
 * ## 计费字段原样透出
 *
 * 每次付费调用的响应都带 `billing`：`charged_usd` 是本次实扣（USD），`balance_after_usd`
 * 是结算后的钱包余额。SDK **不吞掉、也不替客户换算** ——
 * 那是他对账的依据，加工过就不能拿去对账了。`partial` / `missed` 同理。
 *
 * ## 零运行时依赖
 *
 * 只用全局 `fetch`（Node 18+ 内置）。数据与抓取这类客户的环境往往已经塞满
 * axios/node-fetch/undici 的各种版本，再引一个就是制造依赖冲突 ——
 * 而我们要做的事只是发个 POST。
 */
import type { DataCapability, Platform, SearchTool } from "./catalog.js";

export type { DataCapability, Platform, SearchTool };

export const DEFAULT_BASE_URL = "https://api.everyinfra.com";
/** ⚠ 见文件头。比最长的服务端上限（280s）多 20 秒。 */
export const DEFAULT_TIMEOUT_MS = 300_000;
export const DEFAULT_RETRIES = 2;
/** 异步任务还没到终态的状态（GET /api/v1/jobs/{job_id} 的 status）。 */
export const JOB_PENDING = ["submitting", "running", "finalizing"] as const;

/** 金额信封：`credits` 是内部记账单位，对外读 `display.USD`。 */
export type Amount = {
  credits: number;
  base: "USD" | string;
  amount: number;
  display: Record<string, number>;
  per_1k?: Record<string, number>;
  rate_source?: string;
};

export type Billing = {
  charged: boolean;
  /** 本次实扣（USD）；退款/未扣为 0，结果未知为 null。 */
  charged_usd?: number | null;
  /** 本次结算后的钱包余额（USD）；读不到时为 null。 */
  balance_after_usd?: number | null;
  /** 本次实扣的金额信封（`amount.display.USD` 等）；数据、搜索、数据三条线都有，旧响应可能没有。 */
  amount?: Amount;
  /** 以下为兼容字段，对账请用上面的 `_usd` 字段。 */
  credits: number;
  /** @deprecated 人民币兼容字段，对外金额只报美元：读 `charged_usd` 或 `amount`。 */
  cny?: number;
  list_price_credits?: number;
  discount_rate?: number;
  units?: number;
};

/**
 * `GET /api/v1/account` 的响应。金额一律 USD；只列稳定字段，其余原样在索引签名里。
 * 完整说明见 `EveryInfra.account()`。
 */
export type Account = Record<string, unknown> & {
  object: "account";
  currency: "USD";
  balance: {
    total_usd: number;
    paid_usd: number;
    bonus_usd: number;
    bonus_expiring: { amount_usd: number; expires_at: string }[];
  };
  /** 经服务商开通的账户价格由服务商套餐决定，这里为 null。 */
  discount: {
    /** 当前月份和它的时区，只作参考。 */
    month: string;
    timezone: string;
    /** 最近 30 天到账、现在算数的充值合计。 */
    month_topup_usd: number;
    rate: number;
    /** 不再充值的话，`rate` 到这一刻变成 `rate_after`；没有折扣时为 null。 */
    rate_until: string | null;
    rate_after: number | null;
    /** 已在最高档时为 null。 */
    next: { rate: number; threshold_usd: number; gap_usd: number } | null;
    tiers: { threshold_usd: number; rate: number }[];
  } | null;
  rate_limit: Record<string, unknown> & {
    scope: "account";
    requests_per_minute: number;
    key_requests_per_minute: number;
    source: "default" | "package" | "gift" | "recharge" | "provider" | string;
  };
  key: { id: string; name: string; prefix: string; created_at: string | null; expires_at: string | null };
  usage_24h: {
    calls: number;
    succeeded: number;
    failed: number;
    spent_usd: number;
    this_key: { calls: number; succeeded: number; failed: number; spent_usd: number };
  };
  as_of: string;
};

/** 响应整包返回。⚠ 刻意不收窄成 `results` —— `billing` / `partial` / `missed` 都不该被吃掉。 */
export type ApiResponse = Record<string, unknown> & { billing?: Billing };

/**
 * ⚠ `requestId` 一定要留着 —— 那是客服和我们排查一次具体调用的**唯一凭据**。
 * 包成一个只有 message 的 Error，客户报错时我们就只能靠时间戳大海捞针。
 */
export class EveryInfraError extends Error {
  /** 机器可读的原因（服务端 `error.reason`，有才有）。 */
  readonly reason?: string;
  /** 出错的参数名（`error.param`）。 */
  readonly param?: string;
  /** did-you-mean 候选（`error.did_you_mean`），自动修正用它，别解析英文句子。 */
  readonly didYouMean: string[];
  /** 该位置的全部合法值 / 参数 / action（`error.allowed`）。 */
  readonly allowed: string[];
  /** 谁那边的问题（2026-10-21 起每个错误都带）：request（请求要改）/ account（账户要处理）/ service（EveryInfra 这边）。 */
  readonly fault?: "request" | "account" | "service";
  /** 同一个请求原样再发能不能成。 */
  readonly retryable?: boolean;
  /** 能重试时服务端建议的等待秒数和最多次数。 */
  readonly maxRetries?: number;
  /** 同一账户、同一能力最近 10 分钟 EveryInfra 这边失败了几次（服务端数）。 */
  readonly recentFailures?: number;
  /** 按顺序做的 1–3 步。 */
  readonly nextSteps: string[];
  /** 一条已知能跑通的请求（platform、action、params）。 */
  readonly example?: Record<string, unknown>;
  /** 只在确定是 EveryInfra 这边的问题时出现：工单草稿。开单前先问用户。 */
  readonly support?: { ask_user_first: boolean; open_with: string; ticket: Record<string, string> };

  constructor(
    readonly code: string,
    readonly detail: string,
    readonly status = 0,
    readonly requestId = "",
    readonly payload: unknown = null,
  ) {
    super(`[${code}] ${detail}${requestId ? ` (request_id=${requestId})` : ""}`);
    this.name = new.target.name;
    const err = ((payload as { error?: Record<string, unknown> } | null)?.error ?? {}) as Record<string, unknown>;
    this.reason = typeof err.reason === "string" ? err.reason : undefined;
    this.param = typeof err.param === "string" ? err.param : undefined;
    this.didYouMean = Array.isArray(err.did_you_mean) ? (err.did_you_mean as string[]) : [];
    this.allowed = Array.isArray(err.allowed) ? (err.allowed as string[]) : [];
    this.fault = err.fault === "request" || err.fault === "account" || err.fault === "service" ? err.fault : undefined;
    this.retryable = typeof err.retryable === "boolean" ? err.retryable : undefined;
    this.maxRetries = typeof err.max_retries === "number" ? err.max_retries : undefined;
    this.recentFailures = typeof err.recent_failures === "number" ? err.recent_failures : undefined;
    this.nextSteps = Array.isArray(err.next_steps) ? (err.next_steps as string[]) : [];
    this.example = err.example && typeof err.example === "object" ? (err.example as Record<string, unknown>) : undefined;
    this.support = err.support && typeof err.support === "object"
      ? (err.support as { ask_user_first: boolean; open_with: string; ticket: Record<string, string> }) : undefined;
  }
}

/** 401 —— Key 缺失或无效。 */
export class AuthError extends EveryInfraError {}
/** 403 `account_disabled` —— 账号被停用，要联系客服。 */
export class AccountDisabled extends EveryInfraError {}
/**
 * 其余 403 —— 这次请求不被允许：AI 接口要先充值（`ai_topup_required`）或已暂停（`ai_disabled`），
 * Key 的产品线 / 来源 IP 限制（`scope_denied` / `ip_denied`），Key 花到了自己的美元总限额
 * （`key_spend_limit_reached`，没扣费，去控制台调高或换一把 Key），钱包核查中（`wallet_security_hold`）。不重试。
 */
export class PermissionDenied extends EveryInfraError {}
/**
 * ⚠⚠ 结果未知：可能已经执行并扣费。**不重试，也别自己写循环重发** —— 先核对。
 * `refund_outcome_unknown`（退款待确认）、`submission_outcome_unknown`（异步提交待核对，message 里有 job_id）、
 * `network_error`（POST 已发出后断线）。刻意不继承 `UpstreamError`：那个类的含义是「不计费、重试安全」。
 */
export class OutcomeUnknown extends EveryInfraError {}
/** 402 —— 余额不足。⚠ **不重试**：这要人去充值，客户端傻等只是假装在工作。 */
export class QuotaExhausted extends EveryInfraError {}
/**
 * 400 / 422 —— 参数不合约。
 * ⚠ 我们的 `detail` 是**自带修复方案**的（能力名拼错会列出该平台全部 action
 * 并给 did-you-mean）。原样保留，不要截断也不要换成自己的话。
 */
export class BadRequest extends EveryInfraError {}
/** 429 —— 触发限速。`retryAfter` 是服务端建议的等待秒数。 */
export class RateLimited extends EveryInfraError {
  retryAfter?: number;
}
/**
 * 503 —— 服务暂时出错或超时。**契约明写不计费**，所以重试是安全的。
 * `charge_outcome_unknown`（扣款没得到确认，请求没跑）也归这里：服务端一分钟内退回押款，重发不会多收。
 */
export class UpstreamError extends EveryInfraError {}

const BY_CODE: Record<string, typeof EveryInfraError> = {
  unauthorized: AuthError,
  invalid_key: AuthError,
  missing_key: AuthError,
  account_disabled: AccountDisabled,
  quota_exhausted: QuotaExhausted,
  rate_limited: RateLimited,
  upstream_error: UpstreamError,
  timeout: UpstreamError,
  expired_key: AuthError,
  key_in_url_not_accepted: AuthError,
  refund_outcome_unknown: OutcomeUnknown,
  submission_outcome_unknown: OutcomeUnknown,
  // 扣款写库没得到确认、请求没跑：服务端 60 秒内退回押款并作废这张单，原样重发安全
  charge_outcome_unknown: UpstreamError,
  // 控制台充值下单、开工单这两处的码：SDK 现在不调这两个接口，照网关的说法登记好（tests/test_sdk.py 守着）
  checkout_outcome_unknown: OutcomeUnknown,
  support_outcome_unknown: UpstreamError,
  // 同一个 Idempotency-Key 的第一次还在跑：等一会儿重发就拿到它的结果，不会再执行、再扣费
  idempotency_in_progress: UpstreamError,
};

/** 确定请求没发出去的网络错误（连不上、DNS 失败）：重发不会造成第二次执行。 */
const NOT_SENT_CODES = new Set([
  "ECONNREFUSED", "ENOTFOUND", "EAI_AGAIN", "EHOSTUNREACH", "ENETUNREACH", "UND_ERR_CONNECT_TIMEOUT",
]);

function requestNeverSent(e: unknown): boolean {
  const cause = (e as { cause?: { code?: string } } | null)?.cause;
  return typeof cause?.code === "string" && NOT_SENT_CODES.has(cause.code);
}

function newIdempotencyKey(): string {
  const uuid = (globalThis as { crypto?: { randomUUID?: () => string } }).crypto?.randomUUID?.();
  if (uuid) return uuid.replace(/-/g, "");
  let out = "";
  for (let i = 0; i < 32; i++) out += Math.floor(Math.random() * 16).toString(16);
  return out;
}

function pickError(status: number): typeof EveryInfraError {
  if (status === 401) return AuthError;
  if (status === 402) return QuotaExhausted;
  if (status === 403) return PermissionDenied;
  if (status === 429) return RateLimited;
  if (status >= 500) return UpstreamError;
  return BadRequest;
}

/**
 * ⚠ **抖动不是可选的** —— 一批任务同时失败又同时重试，会在下一秒再打一次
 * 同样的峰值，把临时故障变成持续故障。
 */
/** 服务端建议等的秒数超过这个就不自动重试（容量不足会建议 60 秒、暂不可用的能力 900 秒，库不该替调用方睡这么久）。 */
const MAX_AUTO_WAIT_S = 30;

function backoffMs(attempt: number): number {
  return Math.min(8000, 500 * 2 ** attempt) * (0.5 + Math.random());
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

/** 管这一次调用的三个选项，名字和接口文档一样。 */
export type CallOptions = {
  /** 这次最多花多少美元：可能超过就回 422 `max_cost_exceeded`，不执行、不扣费。 */
  max_cost_usd?: number;
  /** 想更快拿到结果：最近一小时通常能在这么多毫秒内答完的先试。不是超时，价格不变。 */
  preferLatencyUnderMs?: number;
  /** 必须有的字段：缺的写在响应的 `missing_fields` 里，扣费不变。 */
  requireFields?: string[];
};

export type ClientOptions = {
  baseUrl?: string;
  timeoutMs?: number;
  retries?: number;
  fetch?: typeof globalThis.fetch;
};

export class EveryInfra {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly retries: number;
  private readonly doFetch: typeof globalThis.fetch;

  constructor(private readonly apiKey: string, opts: ClientOptions = {}) {
    if (!apiKey) throw new Error("apiKey is required");
    this.baseUrl = (opts.baseUrl ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
    this.timeoutMs = opts.timeoutMs ?? DEFAULT_TIMEOUT_MS;
    this.retries = opts.retries ?? DEFAULT_RETRIES;
    this.doFetch = opts.fetch ?? globalThis.fetch;
  }

  private async call(
    method: "GET" | "POST" | "DELETE",
    path: string,
    body?: unknown,
    auth = true,
    opts: { retry?: boolean; idempotencyKey?: string } = {},
  ): Promise<ApiResponse> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      "User-Agent": "everyinfra-node/0.4.0",
    };
    if (auth) headers.Authorization = `Bearer ${this.apiKey}`;
    if (opts.idempotencyKey) headers["Idempotency-Key"] = opts.idempotencyKey;
    const retries = opts.retry === false ? 0 : this.retries;
    // 重发不会造成第二次执行的请求：GET，或带 Idempotency-Key 的提交（服务端按 Key 去重）
    const replaySafe = method === "GET" || Boolean(opts.idempotencyKey);

    for (let attempt = 0; ; attempt++) {
      let res: Response;
      try {
        res = await this.doFetch(`${this.baseUrl}${path}`, {
          method,
          headers,
          body: body === undefined ? undefined : JSON.stringify(body),
          // ⚠ 见文件头：`fetch` 默认永不超时，必须显式给。
          signal: AbortSignal.timeout(this.timeoutMs),
        });
      } catch (e) {
        // ⚠⚠ 只有确定没发出去（或重发不会二次执行）才重试；POST 发出后断线 / 超时，
        // 服务端可能已经执行并扣费，重发就可能付两次钱。
        if (!replaySafe && !requestNeverSent(e)) {
          throw new OutcomeUnknown(
            "network_error",
            `${String(e)}; the request may have been processed and charged — check before sending it again ` +
              '(use mode "async" when you need safe retries)',
          );
        }
        if (attempt >= retries) {
          throw new UpstreamError("network_error", String(e));
        }
        await sleep(backoffMs(attempt));
        continue;
      }

      const text = await res.text();
      let payload: any = {};
      try {
        payload = text ? JSON.parse(text) : {};
      } catch {
        payload = { error: { code: `http_${res.status}`, message: text.slice(0, 200) } };
      }
      if (res.ok) return payload as ApiResponse;

      const err = payload?.error ?? {};
      const code: string = err.code ?? `http_${res.status}`;
      const Cls = BY_CODE[code] ?? pickError(res.status);
      const made = new (Cls as any)(
        code,
        err.message ?? "request failed",
        res.status,
        err.request_id ?? "",
        payload,
      ) as EveryInfraError;
      if (made instanceof RateLimited) {
        const ra = res.headers.get("retry-after") ?? err.retry_after;
        made.retryAfter = ra ? Number(ra) : undefined;
      }

      // ⚠ 只重试「明说不计费」的那些。4xx（含 402）一律直接抛。服务端写了 `retryable` / `max_retries` 就照它；
      // 建议等太久（容量不足会给 60 秒、暂不可用的能力 900 秒）不自动等，交给调用方。
      const retryable = (made instanceof UpstreamError || made instanceof RateLimited) && made.retryable !== false;
      const allowed = made.maxRetries === undefined ? retries : Math.min(retries, made.maxRetries);
      if (!retryable || attempt >= allowed) throw made;
      const serverWait = made instanceof RateLimited && made.retryAfter
        ? made.retryAfter
        : typeof err.retry_after === "number" ? err.retry_after : 0;
      if (serverWait > MAX_AUTO_WAIT_S) throw made;
      await sleep(serverWait ? serverWait * 1000 : backoffMs(attempt));
    }
  }

  // ── 四条付费线 ────────────────────────────────────────────────────
  /**
   * 数据 API。返回整个响应体（含 `results` / `billing` / `partial`）。
   * ⚠ 刻意返回整包：`billing` 是对账依据，`partial`/`missed` 告诉你哪几个没采到。
   */
  data(
    platform: Platform | string,
    action: string,
    params: Record<string, unknown> = {},
    opts: { mode?: "sync" | "async"; idempotencyKey?: string } & CallOptions = {},
  ) {
    const { mode = "sync", idempotencyKey, ...options } = opts;
    // 每次调用都带 Idempotency-Key（不给就生成，只在这次调用的重试之间复用）：同步调用同一个 Key
    // 24 小时内重发拿回第一次的响应、不再扣费；异步提交拿回原任务。跨进程重试同一个逻辑请求时自己传稳定的 Key。
    const body = { platform, action, params, ...(mode === "async" ? { mode } : {}), ...options };
    return this.call("POST", "/api/v1/social", body, true, {
      idempotencyKey: idempotencyKey ?? newIdempotencyKey(),
    });
  }

  /**
   * 查一个异步任务（GET /api/v1/jobs/{job_id}），免费、不计入每分钟限速。
   * `submitting` / `running` / `finalizing` 还在跑；`succeeded` 结果在 `results`；`failed` 看 `error`；
   * `submit_unknown` 表示提交结果还在核对 —— **不要重新提交**，按 `next_action` 处理。
   */
  job(jobId: string) {
    return this.call("GET", `/api/v1/jobs/${encodeURIComponent(jobId)}`);
  }

  /**
   * 轮询到任务离开 submitting / running / finalizing 为止，返回最后一次的响应体；
   * 超过 `timeoutMs` 抛错（任务本身不受影响）。轮询间隔是客户端的选择，不是服务端规则。
   */
  async waitJob(jobId: string, opts: { timeoutMs?: number; intervalMs?: number } = {}) {
    const timeoutMs = opts.timeoutMs ?? 600_000;
    const intervalMs = opts.intervalMs ?? 5_000;
    const deadline = Date.now() + timeoutMs;
    for (;;) {
      const body = await this.job(jobId);
      if (!(JOB_PENDING as readonly unknown[]).includes(body.status)) return body;
      if (Date.now() + intervalMs > deadline) {
        throw new Error(`job ${jobId} still ${String(body.status)} after ${Math.round(timeoutMs / 1000)}s`);
      }
      await sleep(intervalMs);
    }
  }


  /** 搜索。`tool` 见 `searchTools()`。 */
  search(tool: SearchTool | string, params: Record<string, unknown> = {}) {
    return this.call("POST", "/api/v1/search", { tool, params });
  }

  /**
   * AI 接口（OpenAI 兼容）：充值过的账户免费用，不扣余额。按累计充值分档限速（账户内所有 Key 合计）：
   * 不满 $100 每分钟 50 次，满 $100 500 次，满 $500 5000 次；没充值过的账户返回 403 `ai_topup_required`。
   * 这里只做非流式；要流式请用 OpenAI SDK，baseURL 指到 https://api.everyinfra.com/api/v1。
   * 数据清洗的 cleanup* 方法随清洗接口在 2026-10-05 下线。
   */
  chat(messages: unknown[], opts: { model?: string } & Record<string, unknown> = {}) {
    const { model = "gemini-3.6-flash", ...rest } = opts;
    return this.call("POST", "/api/v1/chat/completions", { model, messages, ...rest, stream: false });
  }

  // ── 账户（免费、鉴权）──────────────────────────────────────────────
  /**
   * 读当前 Key 所属账户的摘要：`GET /api/v1/account`。**只读、不计费，也不计入每分钟次数**；
   * 任何产品线范围的 Key 都能读。金额一律 USD（字段带 `_usd`）。
   *
   * - `balance`：`total_usd` = `paid_usd` + `bonus_usd`（扣费时先用赠送余额）；`bonus_expiring` 是还没到期的限时赠送额度。
   * - `discount`：固定为 null，调用按标价扣费。单笔充值满 $100 送余额（$1,000 送 $200），赠送记在 `balance.bonus_usd`。
   * - `rate_limit`：`requests_per_minute` 是账户名下所有 Key 合计的每分钟次数上限（付费调用；AI 接口另有分档），
   *   `key_requests_per_minute` 是这把 Key 实际可用的；`source` 为 default / package / gift / recharge / provider。
   * - `usage_24h`：过去 24 小时整个账户的调用数与实际花费（已退款的不算），`this_key` 是当前这把 Key 的；约 1 分钟延迟。
   *
   * 跑批量时不必每次都调它：每次付费调用的 `billing.balance_after_usd` 已经是扣完后的余额。
   */
  async account(): Promise<Account> {
    return (await this.call("GET", "/api/v1/account")) as unknown as Account;
  }

  // ── 目录（免费、不鉴权）────────────────────────────────────────────

  /** 搜索工具目录。免费、不鉴权。 */
  searchTools() {
    return this.call("GET", "/api/v1/search/tools", undefined, false);
  }

  /**
   * 数据能力目录。免费。
   * ⚠ 默认 `compact`：全量约 1.5MB、精简版约 200KB。**压缩靠去字段不靠截断**，条数是全的。
   */
  dataCatalog(compact = true) {
    return this.call("GET", `/api/v1/social/catalog${compact ? "?compact=1" : ""}`, undefined, false);
  }
}
