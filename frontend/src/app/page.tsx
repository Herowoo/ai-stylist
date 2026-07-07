/* 首页 — 引导用户上传照片或拍照 */

"use client";

import { useState, useRef } from "react";
import { Camera, Upload, Sparkles, ArrowRight, User } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/components/ui/toast";

export default function HomePage() {
  const { isLoggedIn, user, token, logout } = useAuth();
  const { addToast } = useToast();
  const [photo, setPhoto] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const [showCamera, setShowCamera] = useState(false);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => setPhoto(ev.target?.result as string);
    reader.readAsDataURL(file);
  };

  const openCamera = async () => {
    setShowCamera(true);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      if (videoRef.current) videoRef.current.srcObject = stream;
    } catch {
      alert("无法访问摄像头，请检查权限设置");
      setShowCamera(false);
    }
  };

  const capturePhoto = () => {
    if (!videoRef.current) return;
    const canvas = document.createElement("canvas");
    canvas.width = videoRef.current.videoWidth;
    canvas.height = videoRef.current.videoHeight;
    canvas.getContext("2d")?.drawImage(videoRef.current, 0, 0);
    setPhoto(canvas.toDataURL("image/jpeg"));
    // 停止摄像头
    const stream = videoRef.current.srcObject as MediaStream;
    stream?.getTracks().forEach((t) => t.stop());
    setShowCamera(false);
  };

  const handleAnalyze = async () => {
    if (!photo) return;
    if (!isLoggedIn) {
      addToast({ type: "warning", title: "请先登录", message: "AI 分析需要登录后才能使用" });
      return;
    }
    setIsLoading(true);
    try {
      const blob = await fetch(photo).then((r) => r.blob());
      const formData = new FormData();
      formData.append("file", blob, "photo.jpg");
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api/v1"}/users/profile/analyze`, {
        method: "POST",
        headers: token ? { Authorization: `Bearer ${token}` } : {},
        body: formData,
      });
      if (!res.ok) {
        const err = await res.text();
        throw new Error(err || "分析请求失败");
      }
      const data = await res.json();
      sessionStorage.setItem("ai_analysis", JSON.stringify(data));
      addToast({ type: "success", title: "分析完成", message: "已识别你的脸型和肤色，去试试推荐吧！" });
    } catch (e: any) {
      addToast({ type: "error", title: "分析失败", message: e.message || "请稍后重试" });
    } finally {
      setIsLoading(false);
      window.location.href = "/tryon";
    }
  };

  return (
    <main className="flex min-h-screen flex-col items-center justify-center px-4">
      {/* 顶部导航 */}
      <div className="absolute right-4 top-4 flex items-center gap-3">
        {isLoggedIn ? (
          <div className="flex items-center gap-2">
            <Link href="/profile" className="flex items-center gap-1 rounded-full bg-gray-100 px-3 py-1.5 text-sm text-gray-600 hover:bg-gray-200">
              <User className="h-4 w-4" />
              {user?.nickname || "我"}
            </Link>
            <button onClick={logout} className="text-xs text-gray-400 hover:text-gray-600">退出</button>
          </div>
        ) : (
          <>
            <Link href="/login" className="text-sm text-gray-500 hover:text-gray-700">登录</Link>
            <Link href="/register" className="rounded-xl bg-brand-500 px-4 py-1.5 text-sm font-medium text-white shadow-sm hover:bg-brand-600">注册</Link>
          </>
        )}
        <Link href="/profile" className="text-xs text-gray-300 hover:text-gray-500">完善画像</Link>
      </div>

      {/* 品牌标题 */}
      <div className="mb-8 text-center">
        <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-500 to-purple-600 shadow-lg">
          <Sparkles className="h-8 w-8 text-white" />
        </div>
        <h1 className="text-4xl font-bold tracking-tight text-gray-900">
          AI Stylist
        </h1>
        <p className="mt-2 text-lg text-gray-500">
          上传照片，AI 为你推荐最适合的发型与穿搭
        </p>
      </div>

      {/* 照片区域 */}
      <div
        className={`relative w-full max-w-md overflow-hidden rounded-2xl border-2 border-dashed transition-all ${
          photo ? "border-brand-400" : "border-gray-300 hover:border-brand-400"
        }`}
        style={{ aspectRatio: "3/4" }}
      >
        {photo ? (
          <Image
            src={photo}
            alt="用户照片"
            fill
            className="object-cover"
          />
        ) : showCamera ? (
          <div className="relative h-full w-full bg-black">
            <video
              ref={videoRef}
              autoPlay
              playsInline
              className="h-full w-full object-cover"
            />
            <button
              onClick={capturePhoto}
              className="absolute bottom-4 left-1/2 -translate-x-1/2 rounded-full bg-white px-6 py-2 font-medium text-gray-900 shadow-lg"
            >
              拍照
            </button>
          </div>
        ) : (
          <div className="flex h-full flex-col items-center justify-center gap-4 text-gray-400">
            <Upload className="h-12 w-12" />
            <p className="text-lg font-medium">点击上传或拍照</p>
            <p className="text-sm">支持 JPG / PNG，建议上传半身或全身照</p>
          </div>
        )}
      </div>

      {/* 操作按钮 */}
      <div className="mt-6 flex gap-3">
        <button
          onClick={() => fileInputRef.current?.click()}
          className="flex items-center gap-2 rounded-xl border border-gray-300 bg-white px-5 py-2.5 font-medium text-gray-700 shadow-sm transition hover:bg-gray-50"
        >
          <Upload className="h-4 w-4" />
          上传照片
        </button>
        <button
          onClick={openCamera}
          className="flex items-center gap-2 rounded-xl border border-gray-300 bg-white px-5 py-2.5 font-medium text-gray-700 shadow-sm transition hover:bg-gray-50"
        >
          <Camera className="h-4 w-4" />
          拍照
        </button>
      </div>
      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        className="hidden"
        onChange={handleFileUpload}
      />

      {/* AI 分析按钮 */}
      {photo && (
        <button
          onClick={handleAnalyze}
          disabled={isLoading}
          className="mt-6 flex items-center gap-2 rounded-xl bg-gradient-to-r from-brand-500 to-purple-600 px-8 py-3 text-lg font-semibold text-white shadow-lg transition hover:opacity-90 disabled:opacity-60"
        >
          {isLoading ? (
            <>AI 分析中…</>
          ) : (
            <>
              开始 AI 分析
              <ArrowRight className="h-5 w-5" />
            </>
          )}
        </button>
      )}

      {/* 跳过直接浏览 */}
      <Link
        href="/assets/hair"
        className="mt-4 text-sm text-gray-400 underline-offset-2 hover:text-gray-600 hover:underline"
      >
        跳过分析，直接浏览素材库
      </Link>
    </main>
  );
}
