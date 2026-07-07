/* 发型素材库浏览页 */

"use client";

import { useState } from "react";
import Image from "next/image";
import { ArrowLeft, Filter } from "lucide-react";
import Link from "next/link";

const HAIR_ASSETS = [
  { id: "h1", name: "微卷锁骨发", length: "medium", color: "棕", style: "卷发" },
  { id: "h2", name: "直发披肩", length: "long", color: "黑", style: "直发" },
  { id: "h3", name: "高丸子头", length: "short", color: "任意", style: "编发" },
  { id: "h4", name: "波浪大卷", length: "long", color: "棕", style: "卷发" },
  { id: "h5", name: "利落短发", length: "short", color: "黑", style: "直发" },
  { id: "h6", name: "韩式微分", length: "medium", color: "棕", style: "卷发" },
  { id: "h7", name: "法式编发", length: "long", color: "任意", style: "编发" },
  { id: "h8", name: "齐耳短发", length: "short", color: "黑", style: "直发" },
];

const LENGTH_OPTIONS = ["全部", "短发", "中发", "长发"];
const STYLE_OPTIONS = ["全部", "直发", "卷发", "编发"];

export default function HairAssetsPage() {
  const [lengthFilter, setLengthFilter] = useState("全部");
  const [styleFilter, setStyleFilter] = useState("全部");

  const filtered = HAIR_ASSETS.filter((h) => {
    if (lengthFilter !== "全部") {
      const map: Record<string, string> = { "短发": "short", "中发": "medium", "长发": "long" };
      if (h.length !== map[lengthFilter]) return false;
    }
    if (styleFilter !== "全部" && h.style !== styleFilter) return false;
    return true;
  });

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="sticky top-0 z-10 border-b bg-white shadow-sm">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <Link href="/" className="flex items-center gap-2 text-gray-600 hover:text-gray-900">
            <ArrowLeft className="h-5 w-5" />
            <span className="text-sm font-medium">返回</span>
          </Link>
          <span className="font-semibold">发型素材库</span>
          <Filter className="h-5 w-5 text-gray-400" />
        </div>
      </header>

      <div className="mx-auto max-w-5xl px-4 py-4">
        {/* 过滤条 */}
        <div className="mb-4 flex flex-wrap gap-3">
          <div className="flex gap-1 rounded-lg bg-white p-1 shadow-sm">
            {LENGTH_OPTIONS.map((opt) => (
              <button
                key={opt}
                onClick={() => setLengthFilter(opt)}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                  lengthFilter === opt ? "bg-brand-500 text-white" : "text-gray-500 hover:text-gray-700"
                }`}
              >{opt}</button>
            ))}
          </div>
          <div className="flex gap-1 rounded-lg bg-white p-1 shadow-sm">
            {STYLE_OPTIONS.map((opt) => (
              <button
                key={opt}
                onClick={() => setStyleFilter(opt)}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                  styleFilter === opt ? "bg-brand-500 text-white" : "text-gray-500 hover:text-gray-700"
                }`}
              >{opt}</button>
            ))}
          </div>
        </div>

        {/* 素材网格 */}
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4">
          {filtered.map((item) => (
            <Link
              key={item.id}
              href={`/tryon?hair=${item.id}`}
              className="overflow-hidden rounded-xl bg-white shadow-sm transition hover:shadow-md"
            >
              <div className="relative w-full bg-gray-100" style={{ aspectRatio: "3/4" }}>
                <Image src="/placeholder-hair.svg" alt={item.name} fill className="object-cover" />
              </div>
              <div className="p-3">
                <p className="font-medium text-gray-900">{item.name}</p>
                <p className="text-xs text-gray-400">{item.style} · {item.color}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
