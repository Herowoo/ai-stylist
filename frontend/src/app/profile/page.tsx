/* 用户画像页面 — 逐步完善个人信息 */

"use client";

import { useState } from "react";
import { ArrowLeft, ChevronRight, Sparkles } from "lucide-react";
import Link from "next/link";
import { useToast } from "@/components/ui/toast";

type PersonalityTag = "开朗活泼" | "文静内敛" | "干练利落" | "艺术气质" | "温柔优雅" | "幽默风趣";
type StyleTag = "休闲风" | "商务风" | "运动风" | "街头潮牌" | "复古风" | "甜美风" | "极简风" | "波西米亚";
type OccasionTag = "日常通勤" | "约会聚会" | "商务会议" | "运动健身" | "度假旅行" | "正式场合";
type NeedTag = "遮手臂" | "显腿长" | "修饰腰线" | "遮盖腹部" | "显高" | "遮胯宽";

const PERSONALITY_OPTIONS: PersonalityTag[] = [
  "开朗活泼", "文静内敛", "干练利落", "艺术气质", "温柔优雅", "幽默风趣",
];
const STYLE_OPTIONS: StyleTag[] = [
  "休闲风", "商务风", "运动风", "街头潮牌", "复古风", "甜美风", "极简风", "波西米亚",
];
const OCCASION_OPTIONS: OccasionTag[] = [
  "日常通勤", "约会聚会", "商务会议", "运动健身", "度假旅行", "正式场合",
];
const NEED_OPTIONS: NeedTag[] = [
  "遮手臂", "显腿长", "修饰腰线", "遮盖腹部", "显高", "遮胯宽",
];

export default function ProfilePage() {
  const [gender, setGender] = useState<string>("");
  const [age, setAge] = useState<string>("");
  const [personality, setPersonality] = useState<PersonalityTag[]>([]);
  const [styles, setStyles] = useState<StyleTag[]>([]);
  const [occasions, setOccasions] = useState<OccasionTag[]>([]);
  const [needs, setNeeds] = useState<NeedTag[]>([]);
  const [step, setStep] = useState(0);
  const { addToast } = useToast();

  const toggle = <T,>(arr: T[], item: T, setter: (v: T[]) => void) => {
    setter(arr.includes(item) ? arr.filter((i) => i !== item) : [...arr, item]);
  };

  const steps = [
    { title: "你的性别是？", content: (
      <div className="flex gap-3">
        {["男", "女", "不愿透露"].map((g) => (
          <button
            key={g}
            onClick={() => setGender(g)}
            className={`flex-1 rounded-xl border-2 px-6 py-4 text-lg font-medium transition ${
              gender === g ? "border-brand-500 bg-brand-50 text-brand-700" : "border-gray-200 text-gray-600 hover:border-gray-300"
            }`}
          >{g}</button>
        ))}
      </div>
    )},
    { title: "你的年龄是？", content: (
      <input
        type="number"
        value={age}
        onChange={(e) => setAge(e.target.value)}
        placeholder="请输入年龄"
        className="w-full rounded-xl border-2 border-gray-200 px-4 py-3 text-lg outline-none focus:border-brand-400"
      />
    )},
    { title: "你觉得自己是什么性格？（可多选）", content: (
      <div className="flex flex-wrap gap-2">
        {PERSONALITY_OPTIONS.map((p) => (
          <button
            key={p}
            onClick={() => toggle(personality, p, setPersonality)}
            className={`rounded-full border px-4 py-2 text-sm transition ${
              personality.includes(p) ? "border-brand-500 bg-brand-50 text-brand-700" : "border-gray-200 text-gray-600 hover:border-gray-300"
            }`}
          >{p}</button>
        ))}
      </div>
    )},
    { title: "你喜欢的穿衣风格是？（可多选）", content: (
      <div className="flex flex-wrap gap-2">
        {STYLE_OPTIONS.map((s) => (
          <button
            key={s}
            onClick={() => toggle(styles, s, setStyles)}
            className={`rounded-full border px-4 py-2 text-sm transition ${
              styles.includes(s) ? "border-brand-500 bg-brand-50 text-brand-700" : "border-gray-200 text-gray-600 hover:border-gray-300"
            }`}
          >{s}</button>
        ))}
      </div>
    )},
    { title: "你平时穿搭的场合是？（可多选）", content: (
      <div className="flex flex-wrap gap-2">
        {OCCASION_OPTIONS.map((o) => (
          <button
            key={o}
            onClick={() => toggle(occasions, o, setOccasions)}
            className={`rounded-full border px-4 py-2 text-sm transition ${
              occasions.includes(o) ? "border-brand-500 bg-brand-50 text-brand-700" : "border-gray-200 text-gray-600 hover:border-gray-300"
            }`}
          >{o}</button>
        ))}
      </div>
    )},
    { title: "你有什么特殊需求？（可多选）", content: (
      <div className="flex flex-wrap gap-2">
        {NEED_OPTIONS.map((n) => (
          <button
            key={n}
            onClick={() => toggle(needs, n, setNeeds)}
            className={`rounded-full border px-4 py-2 text-sm transition ${
              needs.includes(n) ? "border-brand-500 bg-brand-50 text-brand-700" : "border-gray-200 text-gray-600 hover:border-gray-300"
            }`}
          >{n}</button>
        ))}
      </div>
    )},
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="sticky top-0 z-10 border-b bg-white shadow-sm">
        <div className="mx-auto flex max-w-lg items-center justify-between px-4 py-3">
          <button onClick={() => setStep(Math.max(0, step - 1))} className="text-gray-600 hover:text-gray-900">
            <ArrowLeft className="h-5 w-5" />
          </button>
          <span className="font-semibold">完善个人画像</span>
          <div className="flex items-center gap-1 text-sm text-gray-400">
            <Sparkles className="h-4 w-4" />
            <span>{step + 1}/{steps.length}</span>
          </div>
        </div>
        {/* 进度条 */}
        <div className="h-1 bg-gray-100">
          <div
            className="h-1 bg-gradient-to-r from-brand-500 to-purple-600 transition-all"
            style={{ width: `${((step + 1) / steps.length) * 100}%` }}
          />
        </div>
      </header>

      <div className="mx-auto max-w-lg px-4 py-8">
        <h2 className="mb-6 text-2xl font-bold text-gray-900">{steps[step].title}</h2>
        {steps[step].content}

        <button
          onClick={async () => {
            if (step < steps.length - 1) { setStep(step + 1); return; }
            try {
              const res = await fetch("http://localhost:8001/api/v1/users/profile", {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                  gender: gender || undefined,
                  age: age ? parseInt(age) : undefined,
                  personality_tags: personality,
                  style_tags: styles,
                  occasions: occasions,
                  special_needs: needs,
                }),
              });
              if (!res.ok) throw new Error("保存失败");
              addToast({ type: "success", title: "画像已保存", message: "推荐将会更精准" });
            } catch (e: any) {
              addToast({ type: "error", title: "保存失败", message: e.message });
            }
            window.location.href = "/tryon";
          }}
          className="mt-8 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-brand-500 to-purple-600 px-6 py-3 font-semibold text-white shadow-lg transition hover:opacity-90"
        >
          {step < steps.length - 1 ? (
            <>下一步 <ChevronRight className="h-5 w-5" /></>
          ) : (
            <>完成，去试试吧 <Sparkles className="h-5 w-5" /></>
          )}
        </button>

        <button
          onClick={() => window.location.href = "/tryon"}
          className="mt-4 w-full text-sm text-gray-400 underline-offset-2 hover:text-gray-600 hover:underline"
        >
          跳过，以后再完善
        </button>
      </div>
    </div>
  );
}
