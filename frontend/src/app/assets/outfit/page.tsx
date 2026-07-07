/* 穿搭素材库浏览页 */

"use client";

import { useState } from "react";
import Image from "next/image";
import { ArrowLeft, Filter } from "lucide-react";
import Link from "next/link";

const OUTFIT_ASSETS = [
  { id: "o1", name: "简约白衬衫", category: "上衣", style: "休闲风", season: "四季" },
  { id: "o2", name: "休闲针织衫", category: "上衣", style: "休闲风", season: "秋冬" },
  { id: "o3", name: "通勤西装", category: "外套", style: "商务风", season: "四季" },
  { id: "o4", name: "运动卫衣", category: "上衣", style: "运动风", season: "秋冬" },
  { id: "o5", name: "A字半身裙", category: "下装", style: "甜美风", season: "春夏" },
  { id: "o6", name: "直筒牛仔裤", category: "下装", style: "休闲风", season: "四季" },
  { id: "o7", name: "碎花连衣裙", category: "连衣裙", style: "甜美风", season: "春夏" },
  { id: "o8", name: "短款皮夹克", category: "外套", style: "街头潮牌", season: "春秋" },
];

const CATEGORY_OPTIONS = ["全部", "上衣", "下装", "连衣裙", "外套"];
const STYLE_OPTIONS = ["全部", "休闲风", "商务风", "运动风", "甜美风", "街头潮牌"];

export default function OutfitAssetsPage() {
  const [catFilter, setCatFilter] = useState("全部");
  const [styleFilter, setStyleFilter] = useState("全部");

  const filtered = OUTFIT_ASSETS.filter((o) => {
    if (catFilter !== "全部" && o.category !== catFilter) return false;
    if (styleFilter !== "全部" && o.style !== styleFilter) return false;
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
          <span className="font-semibold">穿搭素材库</span>
          <Filter className="h-5 w-5 text-gray-400" />
        </div>
      </header>

      <div className="mx-auto max-w-5xl px-4 py-4">
        <div className="mb-4 flex flex-wrap gap-3">
          <div className="flex gap-1 rounded-lg bg-white p-1 shadow-sm">
            {CATEGORY_OPTIONS.map((opt) => (
              <button
                key={opt}
                onClick={() => setCatFilter(opt)}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                  catFilter === opt ? "bg-brand-500 text-white" : "text-gray-500 hover:text-gray-700"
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

        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4">
          {filtered.map((item) => (
            <Link
              key={item.id}
              href={`/tryon?outfit=${item.id}`}
              className="overflow-hidden rounded-xl bg-white shadow-sm transition hover:shadow-md"
            >
              <div className="relative w-full bg-gray-100" style={{ aspectRatio: "3/4" }}>
                <Image src="/placeholder-outfit.svg" alt={item.name} fill className="object-cover" />
              </div>
              <div className="p-3">
                <p className="font-medium text-gray-900">{item.name}</p>
                <p className="text-xs text-gray-400">{item.category} · {item.style}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
