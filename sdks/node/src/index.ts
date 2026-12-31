/**
 * EveryInfra 官方 TypeScript / JavaScript 客户端。
 *
 *     npm install everyinfra
 *     # or from GitHub Release:
 *     npm install https://github.com/everyinfra/everyinfra-agent-plugins/releases/download/sdk-v0.4.2/everyinfra-0.4.2.tgz
 *
 * 备选：直接装 GitHub Release 里的同一个包
 *     npm install everyinfra
 *     # or from GitHub Release:
 *     npm install https://github.com/everyinfra/everyinfra-agent-plugins/releases/download/sdk-v0.4.2/everyinfra-0.4.2.tgz
 *
 * 一把 Key、一个钱包，覆盖 184 平台 / 1,913 数据与 SEO/GEO 能力及 17 项 AI 搜索工具；充值过的账户还可以免费用 AI 接口。
 * 完整文档 https://everyinfra.com/docs
 *
 * ⚠⚠ **相对导入必须带 `.js` 扩展名**（即使源文件是 `.ts`）。
 * Node 的 ESM loader 不做扩展名补全，而 tsc **不会替你改写导入路径** ——
 * 用 `moduleResolution: "bundler"` 写成 `from "./client"` 的话：
 * 类型检查通过、单元测试全绿（它们读的是 `.ts` 源码），
 * **只有真的 `import` 编译产物才会炸** `ERR_MODULE_NOT_FOUND`。
 * 也就是说 `npm install` 之后一行都跑不了，而我们这边一片绿。
 * 2026-08-28 实际踩到，是 `node dist/index.js` 跑出来的，不是任何测试。
 */
export {
  EveryInfra,
  EveryInfraError,
  AuthError,
  AccountDisabled,
  QuotaExhausted,
  BadRequest,
  RateLimited,
  UpstreamError,
  PermissionDenied,
  OutcomeUnknown,
  DEFAULT_BASE_URL,
  DEFAULT_TIMEOUT_MS,
  JOB_PENDING,
} from "./client.js";
export type { Amount, Account, ApiResponse, Billing, CallOptions, ClientOptions } from "./client.js";
export type { DataCapability, Platform, SearchTool } from "./catalog.js";
