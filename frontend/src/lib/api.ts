/* API 客户端 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api/v1";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(`API Error ${res.status}: ${err}`);
  }
  return res.json();
}

export const api = {
  // 用户
  register: (data: any) => request("/users/register", { method: "POST", body: JSON.stringify(data) }),
  getProfile: () => request("/users/profile"),
  updateProfile: (data: any) => request("/users/profile", { method: "PUT", body: JSON.stringify(data) }),

  // 推荐
  recommendHair: (data: { user_id: string; limit?: number }) =>
    request("/recommend/hair", { method: "POST", body: JSON.stringify(data) }),
  recommendOutfit: (data: { user_id: string; limit?: number }) =>
    request("/recommend/outfit", { method: "POST", body: JSON.stringify(data) }),

  // 素材
  getHairAssets: (params?: Record<string, string>) => {
    const qs = params ? "?" + new URLSearchParams(params).toString() : "";
    return request(`/assets/hair${qs}`);
  },
  getOutfitAssets: (params?: Record<string, string>) => {
    const qs = params ? "?" + new URLSearchParams(params).toString() : "";
    return request(`/assets/outfit${qs}`);
  },

  // 生成
  createTryOn: (formData: FormData) =>
    fetch(`${API_BASE}/generate/tryon`, { method: "POST", body: formData }).then((r) => r.json()),
  getTaskStatus: (taskId: string) => request(`/generate/status/${taskId}`),
  getTaskResult: (taskId: string) => request(`/generate/result/${taskId}`),

  // 反馈
  submitFeedback: (data: any) => request("/feedback", { method: "POST", body: JSON.stringify(data) }),
};
