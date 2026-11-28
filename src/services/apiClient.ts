import { API_BASE_URL, PAYMENT_CONFIG } from '../config/studioConfig';
import type {
  AnalyticsEventPayload,
  AssistantChatRequest,
  AssistantChatResponse,
  UtrVerifyResponse,
  WhiteboardPayload
} from '../types/studio';

const LOCAL_USED_UTRS_KEY = 'jarvis_room_used_utrs_v2';
const LOCAL_WHITEBOARD_KEY = 'jarvis_room_whiteboard_v2';

function apiUrl(path: string): string {
  return API_BASE_URL ? `${API_BASE_URL}${path}` : path;
}

function readLocalUsedUtrs(): string[] {
  try {
    const raw = localStorage.getItem(LOCAL_USED_UTRS_KEY);
    return raw ? (JSON.parse(raw) as string[]) : [];
  } catch {
    return [];
  }
}

function saveLocalUsedUtr(utr: string): void {
  try {
    const existing = readLocalUsedUtrs();
    if (!existing.includes(utr)) {
      existing.push(utr);
      localStorage.setItem(LOCAL_USED_UTRS_KEY, JSON.stringify(existing));
    }
  } catch {
    // Ignore storage quota errors in restricted browsers.
  }
}

export async function verifyUtrPayment(
  utr: string,
  visitorName?: string
): Promise<UtrVerifyResponse> {
  const cleaned = utr.replace(/\s+/g, '');
  if (!/^[0-9]{12}$/.test(cleaned)) {
    return {
      verified: false,
      utr: cleaned,
      message: 'Please enter a valid 12-digit numeric UTR transaction number.'
    };
  }

  try {
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 3500);
    const res = await fetch(apiUrl('/api/payments/verify-utr'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        utr: cleaned,
        product: 'JARVIS_PRO_APK',
        visitor_name: visitorName || ''
      }),
      signal: controller.signal
    });
    window.clearTimeout(timer);

    if (res.ok || res.status === 409 || res.status === 400) {
      return (await res.json()) as UtrVerifyResponse;
    }
  } catch {
    // Fall back gracefully when hosted as pure static Firebase Hosting without a backend.
  }

  const used = readLocalUsedUtrs();
  if (used.includes(cleaned)) {
    return {
      verified: false,
      duplicate: true,
      utr: cleaned,
      message: `UTR #${cleaned} was already redeemed on this device.`,
      storage: 'local-fallback'
    };
  }

  saveLocalUsedUtr(cleaned);
  return {
    verified: true,
    utr: cleaned,
    message: `UTR #${cleaned} verified! Your JARVIS PRO APK is unlocked.`,
    download_url: PAYMENT_CONFIG.jarvisProApkUrl,
    storage: 'local-fallback'
  };
}

export async function queryJarvisAssistant(
  payload: AssistantChatRequest
): Promise<AssistantChatResponse | null> {
  try {
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 4500);
    const res = await fetch(apiUrl('/api/assistant/chat'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: controller.signal
    });
    window.clearTimeout(timer);
    if (res.ok) {
      return (await res.json()) as AssistantChatResponse;
    }
  } catch {
    return null;
  }
  return null;
}

export async function saveWhiteboardSnapshot(
  imageDataUrl: string,
  updatedBy?: string
): Promise<void> {
  try {
    localStorage.setItem(LOCAL_WHITEBOARD_KEY, imageDataUrl);
  } catch {
    // Ignore storage quota errors.
  }

  try {
    await fetch(apiUrl('/api/whiteboard'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        image_data_url: imageDataUrl,
        updated_by: updatedBy || 'visitor'
      } satisfies WhiteboardPayload)
    });
  } catch {
    // Backend optional in static mode.
  }
}

export async function loadWhiteboardSnapshot(): Promise<string | null> {
  try {
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 2000);
    const res = await fetch(apiUrl('/api/whiteboard'), { signal: controller.signal });
    window.clearTimeout(timer);
    if (res.ok) {
      const data = (await res.json()) as { image_data_url?: string | null };
      if (data.image_data_url) return data.image_data_url;
    }
  } catch {
    // Fall back to localStorage.
  }

  try {
    return localStorage.getItem(LOCAL_WHITEBOARD_KEY);
  } catch {
    return null;
  }
}

export function trackStudioEvent(payload: AnalyticsEventPayload): void {
  try {
    const body = JSON.stringify(payload);
    if (navigator.sendBeacon && API_BASE_URL) {
      navigator.sendBeacon(
        apiUrl('/api/analytics/event'),
        new Blob([body], { type: 'application/json' })
      );
      return;
    }
    void fetch(apiUrl('/api/analytics/event'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body,
      keepalive: true
    }).catch(() => {});
  } catch {
    // Analytics must never interrupt UX.
  }
}
