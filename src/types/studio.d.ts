declare module '*.glsl?raw' {
  const shaderSource: string;
  export default shaderSource;
}

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

export interface PaymentConfig {
  upiId: string;
  originalPriceDisplay: string;
  priceDisplay: string;
  amountInr: number;
  jarvisProApkUrl: string;
  timeJApkUrl: string;
}

export interface ScreenConfig {
  tag: string;
  title: string;
  url: string;
  displayUrl: string;
  cta: string;
  embed: boolean;
  body: string;
}

export interface UtrVerifyRequest {
  utr: string;
  product: string;
  visitor_name?: string;
}

export interface UtrVerifyResponse {
  verified: boolean;
  duplicate?: boolean;
  utr: string;
  message: string;
  download_url?: string;
  order_id?: string;
  storage?: 'sqlite' | 'sqlite+firestore' | 'local-fallback';
}

export interface AssistantChatRequest {
  message: string;
  visitor_name?: string;
  room?: string;
  role?: string;
  goal?: string;
}

export interface AssistantChatResponse {
  reply: string;
  suggested_station?: string | null;
  source: 'gemini' | 'server-rules' | 'local-fallback';
}

export interface WhiteboardPayload {
  image_data_url: string;
  updated_by?: string;
}

export interface AnalyticsEventPayload {
  event_type: string;
  room?: string;
  detail?: string;
}
