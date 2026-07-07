"use client";

import { useState, useEffect } from "react";
// Image replaced with img tags for static placeholder compatibility
import { Sparkles, RefreshCw, Download, ArrowLeft, Star } from "lucide-react";
import Link from "next/link";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/components/ui/toast";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api/v1";

interface AssetItem {
  id: string;
  name: string;
  category: string;
  tags: string[];
  thumbnail_url: string;
}

interface RecommendedItem {
  asset_id: string;
  asset_type: string;
  score: number;
  reasons: string[];
  thumbnail_url: string;
  detail_url: string;
}

export default function TryOnPage() {
  const { token, isLoggedIn } = useAuth();
  const { addToast } = useToast();
  const [activeTab, setActiveTab] = useState<"hair" | "outfit">("hair");
  const [selectedHair, setSelectedHair] = useState<string | null>(null);
  const [selectedOutfit, setSelectedOutfit] = useState<string | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [resultUrl, setResultUrl] = useState<string | null>(null);

  // 推荐列表（带分数排序的）
  const [hairRecommendations, setHairRecommendations] = useState<RecommendedItem[]>([]);
  const [outfitRecommendations, setOutfitRecommendations] = useState<RecommendedItem[]>([]);
  // 降级用的完整素材列表
  const [hairAssets, setHairAssets] = useState<AssetItem[]>([]);
  const [outfitAssets, setOutfitAssets] = useState<AssetItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        if (isLoggedIn && token) {
          // 已登录：调用推荐 API
          const headers = {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          };

          const [hairRes, outfitRes] = await Promise.all([
            fetch(`${API}/recommend/hair`, {
              method: "POST",
              headers,
              body: JSON.stringify({ limit: 8 }),
            }),
            fetch(`${API}/recommend/outfit`, {
              method: "POST",
              headers,
              body: JSON.stringify({ limit: 8 }),
            }),
          ]);

          if (hairRes.ok && outfitRes.ok) {
            const hairData = await hairRes.json();
            const outfitData = await outfitRes.json();
            setHairRecommendations(hairData.items || []);
            setOutfitRecommendations(outfitData.items || []);
          } else {
            throw new Error("推荐 API 返回异常");
          }
        } else {
          throw new Error("未登录");
        }
      } catch (e: any) {
        // 降级：直接获取全部素材
        addToast({ type: "warning", title: "推荐不可用", message: "已降级为素材列表模式" });
        try {
          const [hairRes, outfitRes] = await Promise.all([
            fetch(`${API}/assets/hair`),
            fetch(`${API}/assets/outfit`),
          ]);
          const hairData = await hairRes.json();
          const outfitData = await outfitRes.json();
          setHairAssets(hairData.items || []);
          setOutfitAssets(outfitData.items || []);
        } catch (e2: any) {
          addToast({ type: "error", title: "加载失败", message: "无法加载素材，请检查后端服务" });
        }
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [isLoggedIn, token]);

  // 发送反馈到后端
  const sendFeedback = async (assetId: string, assetType: string, action: string, extra: Record<string, any> = {}) => {
    if (!token) return;
    try {
      await fetch(`${API}/feedback`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ asset_id: assetId, asset_type: assetType, action, ...extra }),
      });
    } catch { /* 静默失败 */ }
  };

  // 获取素材名称（推荐模式直接取 name）
  const getHairName = (id: string): string => {
    const item = hairRecommendations.find((r) => r.asset_id === id);
    return item?.name || id.slice(0, 8);
  };

  const getOutfitName = (id: string): string => {
    const item = outfitRecommendations.find((r) => r.asset_id === id);
    return item?.name || id.slice(0, 8);
  };

  // 选择发型
  const handleSelectHair = (id: string) => {
    setSelectedHair(id);
    if (useRecommendation) {
      const item = hairRecommendations.find((r) => r.asset_id === id);
      if (item) {
        sendFeedback(id, "hair", "select", { score: item.score, rank: hairRecommendations.indexOf(item) + 1 });
      }
    }
  };

  // 选择穿搭
  const handleSelectOutfit = (id: string) => {
    setSelectedOutfit(id);
    if (useRecommendation) {
      const item = outfitRecommendations.find((r) => r.asset_id === id);
      if (item) {
        sendFeedback(id, "outfit", "select", { score: item.score, rank: outfitRecommendations.indexOf(item) + 1 });
      }
    }
  };

  const handleGenerate = async () => {
    setIsGenerating(true);
    addToast({ type: "info", title: "生成中", message: "AI 正在处理你的选择…" });
    if (selectedHair) sendFeedback(selectedHair, "hair", "generate");
    if (selectedOutfit) sendFeedback(selectedOutfit, "outfit", "generate");
    await new Promise((r) => setTimeout(r, 2000));
    setResultUrl("/placeholder-hair.svg");
    setIsGenerating(false);
    addToast({ type: "success", title: "生成完成", message: "效果图已展示，可点击保存" });
  };

  // 判断当前是否使用"推荐模式"
  const useRecommendation = hairRecommendations.length > 0 || outfitRecommendations.length > 0;

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="sticky top-0 z-10 border-b bg-white shadow-sm">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <Link href="/" className="flex items-center gap-2 text-gray-600 hover:text-gray-900">
            <ArrowLeft className="h-5 w-5" />
            <span className="text-sm font-medium">返回</span>
          </Link>
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-brand-500" />
            <span className="font-semibold">AI Stylist</span>
          </div>
          <Link href="/profile" className="text-sm text-gray-400 hover:text-brand-500">
            完善画像
          </Link>
          <Link href="/admin" className="text-sm text-gray-400 hover:text-brand-500">
            管理
          </Link>
        </div>
      </header>

      <div className="mx-auto max-w-5xl px-4 py-6">
        {loading ? (
          <div className="flex items-center justify-center py-20 text-gray-400">
            <RefreshCw className="mr-2 h-5 w-5 animate-spin" />
            加载推荐素材中…
          </div>
        ) : (
          <div className="grid gap-6 lg:grid-cols-2">
            {/* 左栏 */}
            <div className="space-y-4">
              <div className="overflow-hidden rounded-xl bg-white shadow-sm">
                <div className="relative w-full bg-gray-100" style={{ aspectRatio: "3/4" }}>
                  {resultUrl ? (
                    <img src={resultUrl} alt="AI生成效果" className="h-full w-full object-cover"
                      onError={(e) => { (e.target as HTMLImageElement).src = "/placeholder-hair.svg"; }} />
                  ) : (
                    <div className="flex h-full items-center justify-center text-gray-400">
                      <div className="text-center">
                        <Sparkles className="mx-auto mb-2 h-10 w-10" />
                        <p className="text-sm">选择素材后点击生成</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {(selectedHair || selectedOutfit) && (
                <button
                  onClick={handleGenerate}
                  disabled={isGenerating}
                  className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-brand-500 to-purple-600 px-6 py-3 font-semibold text-white shadow-lg transition hover:opacity-90 disabled:opacity-60"
                >
                  {isGenerating ? (
                    <><RefreshCw className="h-5 w-5 animate-spin" /> AI 生成中…</>
                  ) : (
                    <><Sparkles className="h-5 w-5" /> 生成 AI 效果</>
                  )}
                </button>
              )}

              {resultUrl && (
                <button className="flex w-full items-center justify-center gap-2 rounded-xl border bg-white px-6 py-3 font-medium text-gray-700 shadow-sm transition hover:bg-gray-50">
                  <Download className="h-5 w-5" /> 保存效果图
                </button>
              )}
            </div>

            {/* 右栏 */}
            <div>
              {/* Tab 切换 */}
              <div className="mb-4 flex rounded-xl bg-white p-1 shadow-sm">
                <button
                  onClick={() => setActiveTab("hair")}
                  className={`flex-1 rounded-lg px-4 py-2 text-sm font-medium transition ${
                    activeTab === "hair"
                      ? "bg-brand-500 text-white shadow"
                      : "text-gray-500 hover:text-gray-700"
                  }`}
                >
                  发型推荐
                  <span className="ml-1 text-xs opacity-70">
                    ({useRecommendation ? hairRecommendations.length : hairAssets.length})
                  </span>
                </button>
                <button
                  onClick={() => setActiveTab("outfit")}
                  className={`flex-1 rounded-lg px-4 py-2 text-sm font-medium transition ${
                    activeTab === "outfit"
                      ? "bg-brand-500 text-white shadow"
                      : "text-gray-500 hover:text-gray-700"
                  }`}
                >
                  穿搭推荐
                  <span className="ml-1 text-xs opacity-70">
                    ({useRecommendation ? outfitRecommendations.length : outfitAssets.length})
                  </span>
                </button>
              </div>

              {/* 未登录提示 */}
              {!isLoggedIn && (
                <div className="mb-4 rounded-lg bg-amber-50 p-3 text-center text-xs text-amber-700">
                  登录后即可获得个性化推荐排序
                  <Link href="/login" className="ml-1 font-medium underline">去登录</Link>
                </div>
              )}

              {/* 推荐列表 */}
              {activeTab === "hair" ? (
                <div className="space-y-3">
                  {(useRecommendation ? hairRecommendations : hairAssets.slice(0, 8)).map((item, idx) => {
                    const id = useRecommendation ? (item as RecommendedItem).asset_id : (item as AssetItem).id;
                    const name = useRecommendation ? getHairName(id) : (item as AssetItem).name;
                    const score = useRecommendation ? (item as RecommendedItem).score : undefined;
                    const reasons = useRecommendation ? (item as RecommendedItem).reasons : undefined;
                    const isSelected = selectedHair === id;

                    return (
                      <button
                        key={id}
                        onClick={() => handleSelectHair(id)}
                        className={`flex w-full items-center gap-3 overflow-hidden rounded-xl border-2 bg-white p-2 text-left shadow-sm transition hover:shadow-md ${
                          isSelected ? "border-brand-500 ring-2 ring-brand-200" : "border-transparent"
                        }`}
                      >
                        {/* 缩略图 */}
                        <div className="relative h-16 w-16 flex-shrink-0 overflow-hidden rounded-lg bg-gray-100">
                          <img
                            src={item.thumbnail_url || "/placeholder-hair.svg"}
                            alt={name}
                            className="h-full w-full object-cover"
                            onError={(e) => { (e.target as HTMLImageElement).src = "/placeholder-hair.svg"; }}
                          />
                        </div>
                        {/* 信息 */}
                        <div className="min-w-0 flex-1">
                          <p className="truncate text-sm font-medium text-gray-900">{name}</p>
                          {score !== undefined && (
                            <div className="mt-0.5 flex items-center gap-1">
                              <Star className="h-3 w-3 text-amber-400" />
                              <span className="text-xs font-medium text-amber-600">{score.toFixed(2)}</span>
                            </div>
                          )}
                          {reasons && reasons.length > 0 && (
                            <div className="mt-0.5 flex flex-wrap gap-1">
                              {reasons.map((r, ri) => (
                                <span key={ri} className="rounded-full bg-brand-50 px-1.5 py-0.5 text-[10px] text-brand-600">
                                  {r}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                        {/* 排名徽章 */}
                        <div className="flex-shrink-0 pr-1">
                          <span className={`flex h-6 w-6 items-center justify-center rounded-full text-xs font-bold ${
                            idx === 0 ? "bg-amber-100 text-amber-700" :
                            idx === 1 ? "bg-gray-100 text-gray-600" :
                            idx === 2 ? "bg-orange-50 text-orange-600" :
                            "bg-gray-50 text-gray-400"
                          }`}>
                            {idx + 1}
                          </span>
                        </div>
                      </button>
                    );
                  })}
                </div>
              ) : (
                <div className="space-y-3">
                  {(useRecommendation ? outfitRecommendations : outfitAssets.slice(0, 8)).map((item, idx) => {
                    const id = useRecommendation ? (item as RecommendedItem).asset_id : (item as AssetItem).id;
                    const name = useRecommendation ? getOutfitName(id) : (item as AssetItem).name;
                    const score = useRecommendation ? (item as RecommendedItem).score : undefined;
                    const reasons = useRecommendation ? (item as RecommendedItem).reasons : undefined;
                    const isSelected = selectedOutfit === id;

                    return (
                      <button
                        key={id}
                        onClick={() => handleSelectOutfit(id)}
                        className={`flex w-full items-center gap-3 overflow-hidden rounded-xl border-2 bg-white p-2 text-left shadow-sm transition hover:shadow-md ${
                          isSelected ? "border-brand-500 ring-2 ring-brand-200" : "border-transparent"
                        }`}
                      >
                        <div className="relative h-16 w-16 flex-shrink-0 overflow-hidden rounded-lg bg-gray-100">
                          <img
                            src={item.thumbnail_url || "/placeholder-outfit.svg"}
                            alt={name}
                            className="h-full w-full object-cover"
                            onError={(e) => { (e.target as HTMLImageElement).src = "/placeholder-outfit.svg"; }}
                          />
                        </div>
                        <div className="min-w-0 flex-1">
                          <p className="truncate text-sm font-medium text-gray-900">{name}</p>
                          {score !== undefined && (
                            <div className="mt-0.5 flex items-center gap-1">
                              <Star className="h-3 w-3 text-amber-400" />
                              <span className="text-xs font-medium text-amber-600">{score.toFixed(2)}</span>
                            </div>
                          )}
                          {reasons && reasons.length > 0 && (
                            <div className="mt-0.5 flex flex-wrap gap-1">
                              {reasons.map((r, ri) => (
                                <span key={ri} className="rounded-full bg-brand-50 px-1.5 py-0.5 text-[10px] text-brand-600">
                                  {r}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                        <div className="flex-shrink-0 pr-1">
                          <span className={`flex h-6 w-6 items-center justify-center rounded-full text-xs font-bold ${
                            idx === 0 ? "bg-amber-100 text-amber-700" :
                            idx === 1 ? "bg-gray-100 text-gray-600" :
                            idx === 2 ? "bg-orange-50 text-orange-600" :
                            "bg-gray-50 text-gray-400"
                          }`}>
                            {idx + 1}
                          </span>
                        </div>
                      </button>
                    );
                  })}
                </div>
              )}

              {/* 已选提示 */}
              <div className="mt-4 rounded-xl bg-white p-3 shadow-sm">
                <p className="text-sm text-gray-500">
                  已选发型：{selectedHair ? getHairName(selectedHair) : "未选择"}
                </p>
                <p className="text-sm text-gray-500">
                  已选穿搭：{selectedOutfit ? getOutfitName(selectedOutfit) : "未选择"}
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
