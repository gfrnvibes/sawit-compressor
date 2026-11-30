"use client";

import React, { useEffect, useRef, useState } from "react";
import {
  ArrowDown,
  ArrowRight,
  ArrowUp,
  Award,
  Bolt,
  Check,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  CircleHelp,
  Clock,
  CloudUpload,
  Coffee,
  ExternalLink,
  Eye,
  FileArchive,
  FileAudio,
  FileCode2,
  FileImage,
  FilePlus2,
  FileSpreadsheet,
  FileText,
  FileVideo,
  Film,
  Flame,
  FolderOpen,
  FolderPlus,
  Forward,
  Gem,
  Github,
  Globe,
  HardDrive,
  Heart,
  Home,
  Image as ImageIcon,
  Info,
  Layers,
  ListChecks,
  Loader2,
  Maximize2,
  Moon,
  Music,
  Pause,
  Play,
  RefreshCw,
  RotateCcw,
  Scale,
  ShieldAlert,
  ShieldCheck,
  Sliders,
  Sparkles,
  Sprout,
  Square,
  Sun,
  Terminal,
  Trash2,
  TriangleAlert,
  UserMinus,
  Wand2,
  X,
  XCircle,
} from "lucide-react";

const STUDIO_TARGETS: Record<string, { label: string; code: string }[]> = {
  video_audio: [
    { label: "MP4 Video (H.265 / H.264 Universal)", code: "mp4" },
    { label: "MKV Video (Matroska Container)", code: "mkv" },
    { label: "MOV Video (Apple QuickTime)", code: "mov" },
    { label: "WEBM Video (VP9 Web Video)", code: "webm" },
    { label: "AVI Video (Legacy Compatible)", code: "avi" },
    { label: "Animated GIF (2-Pass Palette Optimizer)", code: "gif" },
    { label: "MP3 Audio (Extract Audio / Music)", code: "mp3" },
    { label: "WAV Audio (Lossless 16-bit PCM)", code: "wav" },
    { label: "FLAC Audio (Lossless Compressed)", code: "flac" },
    { label: "M4A / AAC Audio", code: "m4a" },
    { label: "OGG Vorbis Audio", code: "ogg" },
  ],
  image_icon: [
    { label: "WEBP Image (Modern Web & High Compression)", code: "webp" },
    { label: "JPG / JPEG Photo (Universal)", code: "jpg" },
    { label: "PNG Image (Lossless Transparency)", code: "png" },
    { label: "ICO App Icon (Multi-Size 16..256px)", code: "ico" },
    { label: "AVIF Image (Next-Gen Ultra Compression)", code: "avif" },
    { label: "TIFF Image (Print & Archival)", code: "tiff" },
    { label: "BMP Bitmap", code: "bmp" },
  ],
  pdf_toolkit: [
    { label: "Merge PDFs (Combine Multiple PDFs into 1 File)", code: "merge_pdf" },
    { label: "Images ➔ 1 Combined PDF (Compile Photos to 1 PDF)", code: "images_to_single_pdf" },
    { label: "Images ➔ Separate PDFs (Each Photo to PDF)", code: "images_to_separate_pdfs" },
    { label: "PDF ➔ JPG Images (Export PDF Pages to JPG)", code: "pdf_to_jpg" },
    { label: "PDF ➔ PNG Images (Export PDF Pages to PNG)", code: "pdf_to_png" },
    { label: "Split / Extract PDF Range (Extract Custom Pages)", code: "split_extract" },
    { label: "Split PDF into Single Pages (Burst All Pages)", code: "split_all" },
  ],
  office_pdf: [
    { label: "PDF ➔ Microsoft Word (.DOCX Editable Document)", code: "pdf_to_docx" },
    { label: "Office (.DOCX / .PPTX / .XLSX) ➔ PDF Document", code: "office_to_pdf" },
  ],
};

type NavPage =
  | "home"
  | "compress"
  | "conv_video"
  | "conv_image"
  | "conv_pdf"
  | "conv_office"
  | "settings"
  | "logs";

interface ConverterItem {
  path: string;
  name: string;
  ext: string;
  size_fmt: string;
  status: string;
  ok?: boolean;
  output: string;
}

export default function SawItStudioApp() {
  const [appState, setAppState] = useState<any>(null);
  const [activeNav, setActiveNav] = useState<NavPage>("home");
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [isDragging, setIsDragging] = useState(false);

  // Context Menu State
  const [ctxMenu, setCtxMenu] = useState<{
    visible: boolean;
    x: number;
    y: number;
    clickedId: number | null;
  }>({ visible: false, x: 0, y: 0, clickedId: null });

  // Preview Modal State
  const [previewModal, setPreviewModal] = useState<{
    open: boolean;
    items: any[];
    index: number;
    loading: boolean;
    data: any;
  }>({ open: false, items: [], index: 0, loading: false, data: null });

  // Strict Overwrite Confirm Modal State
  const [overwriteModal, setOverwriteModal] = useState<{
    open: boolean;
    onlyIds: number[] | null;
    checked: boolean;
    typedWord: string;
  }>({ open: false, onlyIds: null, checked: false, typedWord: "" });

  // About & Support Modal State
  const [aboutModalOpen, setAboutModalOpen] = useState(false);

  // Converter Studio State
  const [studioMode, setStudioMode] = useState<string>("video_audio");
  const [studioTarget, setStudioTarget] = useState<string>("mp4");
  const [studioAlsoCompress, setStudioAlsoCompress] = useState<boolean>(true);
  const [studioPages, setStudioPages] = useState<string>("all");
  const [studioDpiLayout, setStudioDpiLayout] = useState<string>("fit_150");
  const [studioMergedName, setStudioMergedName] = useState<string>("SawIt_Merged_Output.pdf");
  const [studioFiles, setStudioFiles] = useState<ConverterItem[]>([]);
  const [studioSelectedIdx, setStudioSelectedIdx] = useState<number[]>([]);
  const [studioRunning, setStudioRunning] = useState<boolean>(false);

  // Active Tooltip State
  const [activeTooltip, setActiveTooltip] = useState<string | null>(null);

  const apiBase =
    typeof window !== "undefined" && window.location.port === "3000"
      ? "http://127.0.0.1:18765"
      : "";

  const fetchState = async () => {
    try {
      const res = await fetch(`${apiBase}/api/state`);
      if (res.ok) {
        const data = await res.json();
        setAppState(data);
      }
    } catch {
      // Wait for local server
    }
  };

  useEffect(() => {
    fetchState();
    const timer = setInterval(fetchState, 900);
    return () => clearInterval(timer);
  }, []);

  // Close context menu on window click
  useEffect(() => {
    const closeMenu = () => setCtxMenu((prev) => ({ ...prev, visible: false }));
    window.addEventListener("click", closeMenu);
    return () => window.removeEventListener("click", closeMenu);
  }, []);

  // Keyboard shortcuts for Preview Modal (Left / Right / Esc)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (previewModal.open) {
        if (e.key === "ArrowLeft") {
          navigatePreview(-1);
        } else if (e.key === "ArrowRight") {
          navigatePreview(1);
        } else if (e.key === "Escape") {
          setPreviewModal((p) => ({ ...p, open: false }));
        }
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [previewModal]);

  const t = (key: string, vars?: Record<string, string | number>): string => {
    const catalog = appState?.translations || {};
    let str = catalog[key] || key;
    if (vars) {
      Object.entries(vars).forEach(([k, v]) => {
        str = str.replace(`{${k}}`, String(v));
      });
    }
    return str;
  };

  const isLight = appState?.settings?.theme === "light";

  const updateSetting = async (
    updates: Record<string, any>,
    profile?: string,
    language?: string
  ) => {
    try {
      const res = await fetch(`${apiBase}/api/settings`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ updates, profile, language }),
      });
      if (res.ok) {
        setAppState(await res.json());
      }
    } catch {}
  };

  const navigateToStudio = (nav: NavPage, subTarget?: string) => {
    setActiveNav(nav);
    if (nav === "conv_video") {
      setStudioMode("video_audio");
      setStudioTarget(subTarget || "mp4");
    } else if (nav === "conv_image") {
      setStudioMode("image_icon");
      setStudioTarget(subTarget || "webp");
    } else if (nav === "conv_pdf") {
      setStudioMode("pdf_toolkit");
      setStudioTarget(subTarget || "merge_pdf");
    } else if (nav === "conv_office") {
      setStudioMode("office_pdf");
      setStudioTarget(subTarget || "pdf_to_docx");
    }
  };

  const triggerNativeBrowse = async (
    mode: "files" | "folder" | "output_dir",
    forConverter: boolean = false
  ) => {
    try {
      const res = await fetch(`${apiBase}/api/dialog/browse`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mode,
          enqueue_to_compressor: !forConverter && mode !== "output_dir",
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setAppState(data.state);
        if (forConverter && data.files?.length > 0) {
          addFilesToConverterState(data.files);
        } else if (!forConverter && mode !== "output_dir" && data.added > 0) {
          setActiveNav("compress");
        }
      }
    } catch {}
  };

  const addFilesToConverterState = (newFiles: any[]) => {
    setStudioFiles((prev) => {
      const existing = new Set(prev.map((x) => x.path));
      const next = [...prev];
      for (const f of newFiles) {
        if (!existing.has(f.path)) {
          next.push({
            path: f.path,
            name: f.name,
            ext: f.ext || "",
            size_fmt: f.size_fmt || "",
            status: t("conv_status_ready"),
            output: "—",
          });
          existing.add(f.path);
        }
      }
      return next;
    });
  };

  const handleDropFiles = async (
    e: React.DragEvent<HTMLDivElement>,
    forConverter: boolean = false
  ) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const droppedFiles = Array.from(e.dataTransfer.files || []);
    if (droppedFiles.length === 0) return;

    const formData = new FormData();
    formData.append("enqueue_to_compressor", String(!forConverter));
    droppedFiles.forEach((f) => formData.append("files", f));

    try {
      const res = await fetch(`${apiBase}/api/upload-stage`, {
        method: "POST",
        body: formData,
      });
      if (res.ok) {
        const data = await res.json();
        setAppState(data.state);
        if (forConverter && data.files?.length > 0) {
          addFilesToConverterState(data.files);
        } else if (!forConverter && data.added > 0) {
          setActiveNav("compress");
        }
      }
    } catch {}
  };

  const performQueueAction = async (
    action: "remove_selected" | "reset_pending" | "clear_all",
    ids?: number[]
  ) => {
    try {
      const res = await fetch(`${apiBase}/api/queue/action`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action, ids }),
      });
      if (res.ok) {
        setAppState(await res.json());
        if (action === "clear_all" || action === "remove_selected") {
          setSelectedIds([]);
        }
      }
    } catch {}
  };

  const requestStartBatch = (onlyIds: number[] | null = null) => {
    const queue = appState?.queue || [];
    if (queue.length === 0) return;

    if (appState?.settings?.output_mode === "overwrite") {
      setOverwriteModal({
        open: true,
        onlyIds,
        checked: false,
        typedWord: "",
      });
      return;
    }
    executeStartBatch(onlyIds);
  };

  const executeStartBatch = async (
    onlyIds: number[] | null = null,
    overwriteKeyword?: string
  ) => {
    try {
      const res = await fetch(`${apiBase}/api/batch/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          only_ids: onlyIds,
          overwrite_keyword: overwriteKeyword,
        }),
      });
      if (res.ok) {
        setAppState(await res.json());
        setOverwriteModal({ open: false, onlyIds: null, checked: false, typedWord: "" });
      }
    } catch {}
  };

  const controlBatch = async (action: "pause" | "resume" | "cancel") => {
    try {
      const res = await fetch(`${apiBase}/api/batch/control`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action }),
      });
      if (res.ok) {
        setAppState(await res.json());
      }
    } catch {}
  };

  const openPreviewForItem = async (clickedItem: any) => {
    const allQueue: any[] = appState?.queue || [];
    const navList =
      clickedItem.category === "photo" || clickedItem.category === "video"
        ? allQueue.filter((x) => x.category === "photo" || x.category === "video")
        : allQueue;
    const idx = Math.max(
      0,
      navList.findIndex((x) => x.id === clickedItem.id)
    );

    setPreviewModal({
      open: true,
      items: navList,
      index: idx,
      loading: true,
      data: null,
    });
    await loadPreviewAtIndex(navList, idx);
  };

  const loadPreviewAtIndex = async (items: any[], idx: number) => {
    const item = items[idx];
    if (!item) return;
    const targetPath = item.output_path || item.file_path;
    try {
      const res = await fetch(
        `${apiBase}/api/preview?path=${encodeURIComponent(targetPath)}`
      );
      if (res.ok) {
        const pData = await res.json();
        setPreviewModal((prev) => ({
          ...prev,
          index: idx,
          loading: false,
          data: { ...pData, item },
        }));
      }
    } catch {
      setPreviewModal((prev) => ({ ...prev, loading: false }));
    }
  };

  const navigatePreview = async (delta: number) => {
    const nextIdx = previewModal.index + delta;
    if (nextIdx < 0 || nextIdx >= previewModal.items.length) return;
    setPreviewModal((p) => ({ ...p, index: nextIdx, loading: true }));
    await loadPreviewAtIndex(previewModal.items, nextIdx);
  };

  const openInExplorer = async (
    path: string,
    selectFile: boolean = true,
    playFile: boolean = false
  ) => {
    if (!path || path === "—") return;
    await fetch(`${apiBase}/api/explorer/open`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path, select_file: selectFile, play_file: playFile }),
    });
  };

  const runConverterBatch = async () => {
    if (studioRunning || studioFiles.length === 0) return;
    setStudioRunning(true);
    setStudioFiles((prev) =>
      prev.map((f) => ({ ...f, status: t("conv_status_working") }))
    );

    try {
      const res = await fetch(`${apiBase}/api/converter/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          studio_mode: studioMode,
          target_code: studioTarget,
          file_paths: studioFiles.map((f) => f.path),
          also_compress: studioAlsoCompress,
          page_range: studioPages,
          dpi_layout: studioDpiLayout,
          merged_filename: studioMergedName,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setAppState(data.state);
        const resMap = new Map<string, any>();
        (data.results || []).forEach((r: any) => resMap.set(r.input, r));
        setStudioFiles((prev) =>
          prev.map((f) => {
            const match = resMap.get(f.path);
            if (!match) return f;
            return {
              ...f,
              ok: match.ok,
              status: match.ok ? t("conv_status_done") : `FAILED: ${match.message}`,
              output: match.output || "—",
            };
          })
        );
      }
    } finally {
      setStudioRunning(false);
    }
  };

  const moveConverterItem = (dir: -1 | 1) => {
    if (studioSelectedIdx.length === 0) return;
    const idx = studioSelectedIdx[0];
    const targetIdx = idx + dir;
    if (targetIdx < 0 || targetIdx >= studioFiles.length) return;
    const copy = [...studioFiles];
    const temp = copy[idx];
    copy[idx] = copy[targetIdx];
    copy[targetIdx] = temp;
    setStudioFiles(copy);
    setStudioSelectedIdx([targetIdx]);
  };

  const queue: any[] = appState?.queue || [];
  const allQueueSelected =
    queue.length > 0 && selectedIds.length === queue.length;

  const toggleSelectAllQueue = () => {
    if (allQueueSelected) {
      setSelectedIds([]);
    } else {
      setSelectedIds(queue.map((q) => q.id));
    }
  };

  const toggleRowSelect = (id: number) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const settings = appState?.settings || {};
  const hwBadge = appState?.hardware?.badge_text || "NVIDIA NVENC / CPU";
  const lifeStats = appState?.lifetime_stats || {};
  const batchState = appState?.batch || {};
  const expectedKeyword = (appState?.overwrite_keyword || "OVERWRITE").toUpperCase();
  const overwriteValid =
    overwriteModal.checked &&
    [expectedKeyword, "OVERWRITE", "TIMPA"].includes(
      overwriteModal.typedWord.trim().toUpperCase()
    );

  // Category icon helper
  const renderCatIcon = (cat: string) => {
    const c = (cat || "").toLowerCase();
    if (c === "video") return <Film className="w-4 h-4 text-purple-400 shrink-0" />;
    if (c === "photo") return <ImageIcon className="w-4 h-4 text-sky-400 shrink-0" />;
    if (c === "pdf") return <FileText className="w-4 h-4 text-rose-400 shrink-0" />;
    if (c === "office")
      return <FileSpreadsheet className="w-4 h-4 text-amber-400 shrink-0" />;
    return <Music className="w-4 h-4 text-emerald-400 shrink-0" />;
  };

  // InfoLabel with (?) Tooltip Popover
  const InfoLabel = ({ label, tip }: { label: string; tip: string }) => (
    <div className="flex items-center gap-1.5 text-xs font-medium text-zinc-300">
      <span>{label}</span>
      {tip && (
        <div className="relative group inline-flex items-center">
          <span className="w-4 h-4 rounded-full bg-emerald-500/15 border border-emerald-500/40 text-emerald-400 text-[10px] font-bold inline-flex items-center justify-center cursor-help group-hover:bg-emerald-500 group-hover:text-zinc-950 transition-colors">
            ?
          </span>
          <div className="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-200 absolute left-6 bottom-full mb-1.5 z-50 w-64 p-2.5 rounded-lg bg-zinc-900/95 backdrop-blur-md border border-emerald-500/40 text-[11px] leading-relaxed text-zinc-200 shadow-2xl whitespace-pre-line">
            {tip}
          </div>
        </div>
      )}
    </div>
  );

  return (
    <div
      className={`h-screen w-screen flex overflow-hidden transition-colors duration-300 ${
        isLight
          ? "artcraft-ambient-light text-slate-900"
          : "artcraft-ambient-bg text-zinc-100"
      }`}
    >
      {/* ====================================================================
          1. LEFT VERTICAL SIDEBAR (ArtCraft Obsidian Navigation)
         ==================================================================== */}
      <aside
        className={`w-60 shrink-0 flex flex-col justify-between border-r transition-colors duration-300 ${
          isLight
            ? "bg-white/90 border-slate-200"
            : "bg-[#111318]/90 backdrop-blur-xl border-[#232733]"
        }`}
      >
        <div className="p-3.5 space-y-1 overflow-y-auto">
          {/* Brand Logo */}
          <div className="flex items-center justify-between px-2.5 py-2 mb-2">
            <div
              onClick={() => setActiveNav("home")}
              className="flex items-center gap-2.5 cursor-pointer group"
            >
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-emerald-400 to-teal-600 flex items-center justify-center shadow-lg shadow-emerald-500/20 group-hover:scale-105 transition-transform">
                <Sprout className="w-4 h-4 text-zinc-950 stroke-[2.5]" />
              </div>
              <span className="text-lg font-extrabold tracking-tight bg-gradient-to-r from-white via-zinc-100 to-emerald-300 bg-clip-text text-transparent">
                SawIt
              </span>
            </div>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
              v2.0
            </span>
          </div>

          {/* Nav: Home */}
          <SidebarBtn
            active={activeNav === "home"}
            onClick={() => setActiveNav("home")}
            icon={<Home className="w-4 h-4 text-emerald-400" />}
            label={t("nav_home")}
          />

          {/* Section: COMPRESS */}
          <div className="pt-3 pb-1 px-2.5 text-[10px] font-bold tracking-[0.14em] uppercase text-zinc-500">
            {t("nav_sec_compress")}
          </div>
          <SidebarBtn
            active={activeNav === "compress"}
            onClick={() => setActiveNav("compress")}
            icon={<Bolt className="w-4 h-4 text-emerald-400" />}
            label={t("nav_batch_compress")}
            badge={queue.length > 0 ? String(queue.length) : undefined}
            badgeColor="emerald"
          />
          <SidebarBtn
            active={activeNav === "settings"}
            onClick={() => setActiveNav("settings")}
            icon={<Sliders className="w-4 h-4 text-sky-400" />}
            label={t("nav_settings")}
          />

          {/* Section: CONVERT & STUDIO */}
          <div className="pt-3 pb-1 px-2.5 text-[10px] font-bold tracking-[0.14em] uppercase text-zinc-500">
            {t("nav_sec_studio")}
          </div>
          <SidebarBtn
            active={activeNav === "conv_video"}
            onClick={() => navigateToStudio("conv_video")}
            icon={<Film className="w-4 h-4 text-purple-400" />}
            label={t("nav_conv_video")}
            badge="GPU"
            badgeColor="purple"
          />
          <SidebarBtn
            active={activeNav === "conv_image"}
            onClick={() => navigateToStudio("conv_image")}
            icon={<ImageIcon className="w-4 h-4 text-sky-400" />}
            label={t("nav_conv_image")}
            badge="ICO"
            badgeColor="sky"
          />
          <SidebarBtn
            active={activeNav === "conv_pdf"}
            onClick={() => navigateToStudio("conv_pdf")}
            icon={<FileText className="w-4 h-4 text-rose-400" />}
            label={t("nav_conv_pdf")}
            badge="NEW"
            badgeColor="rose"
          />
          <SidebarBtn
            active={activeNav === "conv_office"}
            onClick={() => navigateToStudio("conv_office")}
            icon={<FileSpreadsheet className="w-4 h-4 text-amber-400" />}
            label={t("nav_conv_office")}
            badge="DOCX"
            badgeColor="amber"
          />

          {/* Section: SYSTEM */}
          <div className="pt-3 pb-1 px-2.5 text-[10px] font-bold tracking-[0.14em] uppercase text-zinc-500">
            {t("nav_sec_system")}
          </div>
          <SidebarBtn
            active={activeNav === "logs"}
            onClick={() => setActiveNav("logs")}
            icon={<Terminal className="w-4 h-4 text-zinc-400" />}
            label={t("nav_logs")}
          />
        </div>

        {/* Bottom Sidebar: Lifetime Saved Gradient Card + High-Contrast White CTA */}
        <div className="p-3.5 space-y-2.5 border-t border-[#232733]">
          <div
            onClick={() => setAboutModalOpen(true)}
            className="p-2.5 rounded-xl bg-gradient-to-br from-emerald-500/10 via-teal-500/5 to-amber-500/10 border border-emerald-500/25 cursor-pointer hover:border-emerald-400/50 transition-all"
          >
            <div className="flex items-center gap-2 text-xs font-bold text-emerald-400">
              <Award className="w-4 h-4 text-amber-400 shrink-0" />
              <span className="truncate">
                {lifeStats.lifetime_saved_fmt || "0 B"} ({lifeStats.total_files_compressed || 0})
              </span>
            </div>
            {batchState.session_saved_pct > 0 && (
              <div className="mt-1 text-[11px] font-semibold text-amber-300/90 truncate">
                {t("footer_session", {
                  saved: batchState.session_saved_fmt,
                  percent: batchState.session_saved_pct,
                })}
              </div>
            )}
          </div>

          <a
            href={appState?.support_info?.primary_url || "https://saweria.co/sawit"}
            target="_blank"
            rel="noreferrer"
            className="w-full py-2.5 px-3 rounded-lg bg-white text-zinc-950 hover:bg-gradient-to-r hover:from-emerald-400 hover:to-teal-300 font-bold text-xs tracking-wider uppercase flex items-center justify-center gap-2 shadow-lg transition-all duration-200 hover:scale-[1.01]"
          >
            <Coffee className="w-4 h-4 stroke-[2.5]" />
            <span className="truncate">{t("btn_support")}</span>
          </a>
        </div>
      </aside>

      {/* ====================================================================
          2. RIGHT MAIN CONTENT AREA (Top Header + Dynamic Workspace)
         ==================================================================== */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Top Minimalist Header Bar */}
        <header
          className={`h-14 shrink-0 px-6 flex items-center justify-between border-b ${
            isLight
              ? "bg-white/80 border-slate-200"
              : "bg-[#0e1015]/80 backdrop-blur-md border-[#232733]"
          }`}
        >
          <div className="flex items-center gap-3 min-w-0">
            <span className="px-2.5 py-1 rounded-md text-[11px] font-bold tracking-widest uppercase bg-zinc-800/90 text-zinc-100 border border-zinc-700/80">
              {activeNav.toUpperCase().replace("_", " ")}
            </span>
            <p className="text-xs text-zinc-400 truncate hidden md:block">
              {t("app_tagline")}
            </p>
          </div>

          <div className="flex items-center gap-2.5">
            {/* GPU Hardware Acceleration Pill */}
            <div className="hidden sm:flex items-center gap-1.5 px-3 py-1 rounded-lg bg-gradient-to-r from-emerald-500/15 to-teal-500/10 border border-emerald-500/35 text-emerald-300 text-xs font-semibold">
              <HardDrive className="w-3.5 h-3.5 text-emerald-400" />
              <span className="truncate max-w-[260px]">{hwBadge}</span>
            </div>

            {/* About Button */}
            <button
              onClick={() => setAboutModalOpen(true)}
              className="px-3 py-1.5 rounded-lg bg-amber-500/10 hover:bg-amber-500/20 border border-amber-500/30 text-amber-300 text-xs font-semibold flex items-center gap-1.5 transition-all"
            >
              <Gem className="w-3.5 h-3.5 text-amber-400" />
              <span>{t("btn_about_support")}</span>
            </button>

            {/* Theme Toggle */}
            <button
              onClick={() =>
                updateSetting({ theme: isLight ? "dark" : "light" })
              }
              className="p-1.5 rounded-lg bg-zinc-800/80 hover:bg-zinc-700 border border-zinc-700 text-zinc-200 transition-all"
              title={t("btn_theme_toggle")}
            >
              {isLight ? (
                <Moon className="w-4 h-4 text-amber-400" />
              ) : (
                <Sun className="w-4 h-4 text-emerald-400" />
              )}
            </button>

            {/* 6-Language Live Switcher */}
            <div className="relative flex items-center">
              <Globe className="w-3.5 h-3.5 text-emerald-400 absolute left-2.5 pointer-events-none" />
              <select
                value={appState?.language || "id"}
                onChange={(e) => updateSetting({}, undefined, e.target.value)}
                className="pl-8 pr-6 py-1.5 rounded-lg bg-zinc-900/90 hover:border-emerald-500/60 border border-zinc-700/90 text-xs font-semibold text-zinc-200 focus:outline-none focus:border-emerald-500 transition-colors cursor-pointer"
              >
                {Object.entries(
                  appState?.supported_languages || {
                    id: "[ID] Bahasa Indonesia",
                    en: "[US] English (US)",
                  }
                ).map(([code, label]) => (
                  <option key={code} value={code} className="bg-zinc-900 text-zinc-100">
                    {String(label)}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </header>

        {/* ====================================================================
            WORKSPACE CONTENT AREA
           ==================================================================== */}
        <main className="flex-1 overflow-y-auto p-6">
          {/* ----------------------------------------------------------------
              PAGE 0: ARTCRAFT BENTO HOME DASHBOARD
             ---------------------------------------------------------------- */}
          {activeNav === "home" && (
            <div className="max-w-6xl mx-auto space-y-6 animate-fadeIn">
              {/* Hero Header */}
              <div className="space-y-2 pt-2">
                <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
                  <span className="bg-gradient-to-r from-white via-zinc-100 to-emerald-400 bg-clip-text text-transparent">
                    {t("hero_title")}
                  </span>
                </h1>
                <p className="text-sm text-zinc-400 max-w-2xl">
                  {t("hero_subtitle")}
                </p>
              </div>

              {/* Section Divider */}
              <div className="pt-2 border-b border-[#252936] pb-2 flex items-center justify-between">
                <span className="text-[11px] font-bold tracking-[0.16em] uppercase text-zinc-400">
                  COMPRESS &amp; CONVERT STUDIO
                </span>
                <span className="text-[11px] text-emerald-400 font-medium flex items-center gap-1">
                  <ShieldCheck className="w-3.5 h-3.5" /> 100% Local &amp; Offline Engine
                </span>
              </div>

              {/* 3x2 ArtCraft Bento Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <BentoCard
                  title={t("card_compress_title")}
                  desc={t("card_compress_desc")}
                  badge="CORE"
                  accent="emerald"
                  icon={<Bolt className="w-5 h-5 text-emerald-400" />}
                  onClick={() => setActiveNav("compress")}
                />
                <BentoCard
                  title={t("card_video_title")}
                  desc={t("card_video_desc")}
                  badge="GPU"
                  accent="purple"
                  icon={<Film className="w-5 h-5 text-purple-400" />}
                  onClick={() => navigateToStudio("conv_video", "mp4")}
                />
                <BentoCard
                  title={t("card_image_title")}
                  desc={t("card_image_desc")}
                  badge="ICO"
                  accent="sky"
                  icon={<ImageIcon className="w-5 h-5 text-sky-400" />}
                  onClick={() => navigateToStudio("conv_image", "webp")}
                />
                <BentoCard
                  title={t("card_pdf_merge_title")}
                  desc={t("card_pdf_merge_desc")}
                  badge="STUDIO"
                  accent="rose"
                  icon={<FileText className="w-5 h-5 text-rose-400" />}
                  onClick={() => navigateToStudio("conv_pdf", "merge_pdf")}
                />
                <BentoCard
                  title={t("card_pdf_img_title")}
                  desc={t("card_pdf_img_desc")}
                  badge="NEW"
                  accent="teal"
                  icon={<Layers className="w-5 h-5 text-teal-400" />}
                  onClick={() => navigateToStudio("conv_pdf", "images_to_single_pdf")}
                />
                <BentoCard
                  title={t("card_office_title")}
                  desc={t("card_office_desc")}
                  badge="DOCX"
                  accent="amber"
                  icon={<FileSpreadsheet className="w-5 h-5 text-amber-400" />}
                  onClick={() => navigateToStudio("conv_office", "pdf_to_docx")}
                />
              </div>
            </div>
          )}

          {/* ----------------------------------------------------------------
              PAGE 1: BATCH COMPRESSOR QUEUE
             ---------------------------------------------------------------- */}
          {activeNav === "compress" && (
            <div className="h-full flex flex-col gap-4">
              {/* Top Control Card (2 Tidy Rows) */}
              <div className="p-4 rounded-xl bg-[#151821]/90 border border-[#252936] space-y-3 shadow-lg">
                {/* Row 1: Profile | Output Location | Custom Folder | Skip Compressed */}
                <div className="flex flex-wrap items-center gap-3">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-zinc-300">
                      {t("lbl_profile")}
                    </span>
                    <select
                      value={settings.active_profile || "default_public"}
                      onChange={(e) => updateSetting({}, e.target.value)}
                      className="px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700/80 hover:border-emerald-500/60 text-xs font-medium text-zinc-100 focus:outline-none"
                    >
                      <option value="default_public">{t("profile_default_public")}</option>
                      <option value="high_quality">{t("profile_high_quality")}</option>
                      <option value="balanced">{t("profile_balanced")}</option>
                      <option value="extreme">{t("profile_extreme")}</option>
                      <option value="production">{t("profile_production")}</option>
                    </select>
                  </div>

                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-zinc-300">
                      {t("lbl_output_mode")}
                    </span>
                    <select
                      value={settings.output_mode || "safe_copy"}
                      onChange={(e) => {
                        const mode = e.target.value;
                        updateSetting({ output_mode: mode });
                        if (mode === "custom_folder" && !settings.custom_output_dir) {
                          triggerNativeBrowse("output_dir");
                        }
                      }}
                      className={`px-3 py-1.5 rounded-lg border text-xs font-semibold focus:outline-none transition-colors ${
                        settings.output_mode === "overwrite"
                          ? "bg-rose-500/15 border-rose-500 text-rose-300"
                          : "bg-[#1c202b] border-zinc-700/80 hover:border-emerald-500/60 text-zinc-100"
                      }`}
                    >
                      <option value="safe_copy">{t("mode_safe_copy")}</option>
                      <option value="custom_folder">{t("mode_custom_folder")}</option>
                      <option value="overwrite">{t("mode_overwrite")}</option>
                    </select>
                  </div>

                  {settings.output_mode === "custom_folder" && (
                    <div className="flex items-center gap-1.5 flex-1 min-w-[240px]">
                      <input
                        type="text"
                        readOnly
                        value={settings.custom_output_dir || ""}
                        placeholder={t("placeholder_out_dir")}
                        className="flex-1 px-2.5 py-1.5 rounded-lg bg-[#11131a] border border-zinc-700 text-xs text-zinc-200"
                      />
                      <button
                        onClick={() => triggerNativeBrowse("output_dir")}
                        className="px-2.5 py-1.5 rounded-lg bg-sky-500/15 hover:bg-sky-500/25 border border-sky-500/40 text-sky-300 text-xs font-semibold flex items-center gap-1"
                      >
                        <FolderPlus className="w-3.5 h-3.5" />
                        <span>{t("btn_browse_out")}</span>
                      </button>
                      {settings.custom_output_dir && (
                        <button
                          onClick={() =>
                            openInExplorer(settings.custom_output_dir, false)
                          }
                          className="px-2.5 py-1.5 rounded-lg bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-500/40 text-emerald-300 text-xs font-semibold flex items-center gap-1"
                        >
                          <ExternalLink className="w-3.5 h-3.5" />
                          <span>{t("btn_open_out")}</span>
                        </button>
                      )}
                    </div>
                  )}

                  <label className="ml-auto flex items-center gap-2 text-xs font-medium text-zinc-300 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={settings.skip_already_compressed ?? true}
                      onChange={(e) =>
                        updateSetting({ skip_already_compressed: e.target.checked })
                      }
                      className="w-4 h-4 rounded accent-emerald-500 cursor-pointer"
                    />
                    <span>{t("chk_skip_compressed")}</span>
                  </label>
                </div>

                <div className="border-t border-[#252936]" />

                {/* Row 2: Active Category Filters | Min Size Filter */}
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex flex-wrap items-center gap-4">
                    <span className="text-xs font-semibold text-zinc-300">
                      {t("lbl_categories")}
                    </span>
                    {(
                      [
                        ["video", t("cat_video")],
                        ["photo", t("cat_photo")],
                        ["pdf", t("cat_pdf")],
                        ["office", t("cat_office")],
                        ["audio_gif", t("cat_audio_gif")],
                      ] as const
                    ).map(([catKey, label]) => (
                      <label
                        key={catKey}
                        className="flex items-center gap-1.5 text-xs font-medium text-zinc-200 cursor-pointer hover:text-emerald-300 transition-colors"
                      >
                        <input
                          type="checkbox"
                          checked={settings.categories?.[catKey] ?? true}
                          onChange={(e) =>
                            updateSetting({
                              categories: { [catKey]: e.target.checked },
                            })
                          }
                          className="w-4 h-4 rounded accent-emerald-500 cursor-pointer"
                        />
                        <span>{label}</span>
                      </label>
                    ))}
                  </div>

                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-zinc-300">
                      {t("lbl_min_size")}
                    </span>
                    <input
                      type="number"
                      min={0}
                      max={102400}
                      value={settings.min_file_size_kb || 0}
                      onChange={(e) =>
                        updateSetting({
                          min_file_size_kb: Math.max(0, Number(e.target.value)),
                        })
                      }
                      className="w-24 px-2.5 py-1 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs font-semibold text-zinc-100 focus:outline-none focus:border-emerald-500"
                    />
                  </div>
                </div>
              </div>

              {/* Action Toolbar */}
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    onClick={() => triggerNativeBrowse("files", false)}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-[#222736] border border-zinc-700/80 hover:border-emerald-500/60 text-xs font-semibold flex items-center gap-1.5 transition-all"
                  >
                    <FilePlus2 className="w-4 h-4 text-emerald-400" />
                    <span>{t("btn_add_files")}</span>
                  </button>
                  <button
                    onClick={() => triggerNativeBrowse("folder", false)}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-[#222736] border border-zinc-700/80 hover:border-amber-500/60 text-xs font-semibold flex items-center gap-1.5 transition-all"
                  >
                    <FolderPlus className="w-4 h-4 text-amber-400" />
                    <span>{t("btn_add_folder")}</span>
                  </button>
                  <button
                    disabled={selectedIds.length === 0}
                    onClick={() =>
                      performQueueAction("remove_selected", selectedIds)
                    }
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-rose-500/15 disabled:opacity-40 border border-zinc-700/80 hover:border-rose-500/50 text-xs font-semibold flex items-center gap-1.5 transition-all"
                  >
                    <UserMinus className="w-4 h-4 text-rose-400" />
                    <span>{t("btn_remove_selected")}</span>
                  </button>
                  <button
                    disabled={queue.length === 0}
                    onClick={() => performQueueAction("clear_all")}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-rose-500/20 disabled:opacity-40 border border-zinc-700/80 hover:border-rose-500/50 text-xs font-semibold flex items-center gap-1.5 transition-all"
                  >
                    <Trash2 className="w-4 h-4 text-rose-400" />
                    <span>{t("btn_clear_queue")}</span>
                  </button>

                  {queue.length > 0 && (
                    <span className="pl-2 text-xs font-bold text-emerald-400">
                      {t("lbl_selected_count", {
                        selected: selectedIds.length,
                        total: queue.length,
                      })}
                    </span>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  <button
                    disabled={batchState.is_running || queue.length === 0}
                    onClick={() => requestStartBatch(null)}
                    className="px-5 py-2 rounded-lg bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 disabled:opacity-40 text-zinc-950 font-extrabold text-xs tracking-wide flex items-center gap-2 shadow-lg shadow-emerald-500/20 transition-all hover:scale-[1.01]"
                  >
                    <Bolt className="w-4 h-4 fill-zinc-950" />
                    <span>{t("btn_start")}</span>
                  </button>
                  <button
                    disabled={!batchState.is_running}
                    onClick={() =>
                      controlBatch(batchState.is_paused ? "resume" : "pause")
                    }
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-[#232836] disabled:opacity-40 border border-zinc-700 text-xs font-semibold flex items-center gap-1.5"
                  >
                    {batchState.is_paused ? (
                      <>
                        <Play className="w-3.5 h-3.5 text-emerald-400" />
                        <span>{t("btn_resume")}</span>
                      </>
                    ) : (
                      <>
                        <Pause className="w-3.5 h-3.5 text-amber-400" />
                        <span>{t("btn_pause")}</span>
                      </>
                    )}
                  </button>
                  <button
                    disabled={!batchState.is_running}
                    onClick={() => controlBatch("cancel")}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-rose-500/20 disabled:opacity-40 border border-zinc-700 text-xs font-semibold flex items-center gap-1.5"
                  >
                    <Square className="w-3.5 h-3.5 text-rose-400" />
                    <span>{t("btn_cancel")}</span>
                  </button>
                </div>
              </div>

              {/* Unified Drag & Drop Zone / Queue Table */}
              {queue.length === 0 ? (
                <div
                  onDragOver={(e) => {
                    e.preventDefault();
                    setIsDragging(true);
                  }}
                  onDragLeave={() => setIsDragging(false)}
                  onDrop={(e) => handleDropFiles(e, false)}
                  onClick={() => triggerNativeBrowse("files", false)}
                  className={`flex-1 min-h-[260px] rounded-2xl border-2 border-dashed flex flex-col items-center justify-center p-8 text-center cursor-pointer transition-all duration-300 ${
                    isDragging
                      ? "border-amber-400 bg-amber-500/10 scale-[0.995]"
                      : "border-emerald-500/40 hover:border-emerald-400 bg-gradient-to-b from-[#151923]/80 to-[#11141c]/80 hover:bg-emerald-500/[0.04]"
                  }`}
                >
                  <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-emerald-500/20 to-teal-500/10 border border-emerald-500/30 flex items-center justify-center mb-4 shadow-xl shadow-emerald-500/10">
                    <CloudUpload className="w-8 h-8 text-emerald-400" />
                  </div>
                  <h3 className="text-lg font-bold text-emerald-300 mb-1">
                    {t("drop_title")}
                  </h3>
                  <p className="text-xs text-zinc-400 max-w-lg mb-2">
                    {t("drop_subtitle")}
                  </p>
                  <p className="text-[11px] text-zinc-500 max-w-md">
                    {t("empty_queue_hint")}
                  </p>
                </div>
              ) : (
                <div className="flex-1 flex flex-col gap-2.5 min-h-0">
                  {/* Compact Drop Banner above Table */}
                  <div
                    onDragOver={(e) => {
                      e.preventDefault();
                      setIsDragging(true);
                    }}
                    onDragLeave={() => setIsDragging(false)}
                    onDrop={(e) => handleDropFiles(e, false)}
                    onClick={() => triggerNativeBrowse("files", false)}
                    className="py-2.5 px-4 rounded-xl border border-dashed border-emerald-500/40 hover:border-emerald-400 bg-emerald-500/[0.04] hover:bg-emerald-500/[0.09] flex items-center justify-center gap-2.5 cursor-pointer transition-all"
                  >
                    <CloudUpload className="w-4 h-4 text-emerald-400" />
                    <span className="text-xs font-bold text-emerald-300">
                      {t("drop_title")}
                    </span>
                  </div>

                  {/* Queue Table with Header Checkbox & Per-Row Checkboxes */}
                  <div
                    onDragOver={(e) => e.preventDefault()}
                    onDrop={(e) => handleDropFiles(e, false)}
                    className="flex-1 overflow-auto rounded-xl border border-[#252936] bg-[#141720]/90"
                  >
                    <table className="w-full text-left border-collapse text-xs">
                      <thead className="sticky top-0 z-10 bg-[#191d28] border-b border-[#282d3e] text-zinc-300 uppercase text-[11px] font-bold tracking-wider">
                        <tr>
                          <th className="py-3 px-3 w-10 text-center">
                            <input
                              type="checkbox"
                              checked={allQueueSelected}
                              onChange={toggleSelectAllQueue}
                              className="w-4 h-4 rounded accent-emerald-500 cursor-pointer"
                            />
                          </th>
                          <th className="py-3 px-3">{t("col_file")}</th>
                          <th className="py-3 px-3">{t("col_category")}</th>
                          <th className="py-3 px-3">{t("col_orig_size")}</th>
                          <th className="py-3 px-3">{t("col_new_size")}</th>
                          <th className="py-3 px-3">{t("col_saved")}</th>
                          <th className="py-3 px-3">{t("col_status")}</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[#1f2330]">
                        {queue.map((item) => {
                          const isSel = selectedIds.includes(item.id);
                          return (
                            <tr
                              key={item.id}
                              onClick={() => toggleRowSelect(item.id)}
                              onDoubleClick={() => openPreviewForItem(item)}
                              onContextMenu={(e) => {
                                e.preventDefault();
                                if (!selectedIds.includes(item.id)) {
                                  setSelectedIds([item.id]);
                                }
                                setCtxMenu({
                                  visible: true,
                                  x: e.clientX,
                                  y: e.clientY,
                                  clickedId: item.id,
                                });
                              }}
                              className={`cursor-pointer transition-colors ${
                                isSel
                                  ? "bg-emerald-500/20 hover:bg-emerald-500/25 font-medium"
                                  : "hover:bg-white/[0.04]"
                              }`}
                            >
                              <td
                                className="py-2.5 px-3 text-center"
                                onClick={(e) => e.stopPropagation()}
                              >
                                <input
                                  type="checkbox"
                                  checked={isSel}
                                  onChange={() => toggleRowSelect(item.id)}
                                  className="w-4 h-4 rounded accent-emerald-500 cursor-pointer"
                                />
                              </td>
                              <td className="py-2.5 px-3 flex items-center gap-2 text-zinc-100">
                                {renderCatIcon(item.category)}
                                <span className="truncate max-w-md">
                                  {item.file_name}
                                </span>
                              </td>
                              <td className="py-2.5 px-3 uppercase font-semibold text-zinc-400">
                                {item.category}
                              </td>
                              <td className="py-2.5 px-3 text-zinc-300">
                                {item.orig_size_fmt}
                              </td>
                              <td className="py-2.5 px-3 text-zinc-200">
                                {item.new_size_fmt}
                              </td>
                              <td className="py-2.5 px-3 font-semibold text-emerald-400">
                                {item.saved_fmt}
                              </td>
                              <td className="py-2.5 px-3">
                                <StatusBadge
                                  status={item.status}
                                  message={item.message}
                                  t={t}
                                />
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {/* Large Prominent Animated Gradient Progress Bar */}
              <div className="h-7 rounded-xl bg-[#161922] border border-[#262b38] overflow-hidden relative flex items-center justify-center shadow-inner">
                <div
                  className="absolute left-0 top-0 bottom-0 progress-gradient-animated transition-all duration-300"
                  style={{ width: `${batchState.progress_pct || 0}%` }}
                />
                <span className="relative z-10 text-xs font-extrabold tracking-wider text-white drop-shadow">
                  {batchState.progress_pct || 0}%
                </span>
              </div>
            </div>
          )}

          {/* ----------------------------------------------------------------
              PAGE 2: UNIVERSAL CONVERTER & PDF STUDIO
             ---------------------------------------------------------------- */}
          {(activeNav === "conv_video" ||
            activeNav === "conv_image" ||
            activeNav === "conv_pdf" ||
            activeNav === "conv_office") && (
            <div className="h-full flex flex-col gap-4 animate-fadeIn">
              {/* Top Converter Config Bar */}
              <div className="p-4 rounded-xl bg-[#151821]/90 border border-[#252936] space-y-3 shadow-lg">
                <div className="flex flex-wrap items-center gap-3">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-zinc-300">
                      {t("conv_lbl_tool")}
                    </span>
                    <select
                      value={studioMode}
                      onChange={(e) => {
                        const m = e.target.value;
                        setStudioMode(m);
                        setStudioTarget(STUDIO_TARGETS[m]?.[0]?.code || "mp4");
                      }}
                      className="px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs font-semibold text-zinc-100"
                    >
                      <option value="video_audio">{t("nav_conv_video")}</option>
                      <option value="image_icon">{t("nav_conv_image")}</option>
                      <option value="pdf_toolkit">{t("nav_conv_pdf")}</option>
                      <option value="office_pdf">{t("nav_conv_office")}</option>
                    </select>
                  </div>

                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-zinc-300">
                      {t("conv_lbl_target")}
                    </span>
                    <select
                      value={studioTarget}
                      onChange={(e) => setStudioTarget(e.target.value)}
                      className="px-3 py-1.5 rounded-lg bg-[#1c202b] border border-emerald-500/40 text-xs font-semibold text-emerald-300"
                    >
                      {(STUDIO_TARGETS[studioMode] || []).map((opt) => (
                        <option key={opt.code} value={opt.code}>
                          {opt.label}
                        </option>
                      ))}
                    </select>
                  </div>

                  <label className="ml-auto flex items-center gap-2 text-xs font-medium text-zinc-200 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={studioAlsoCompress}
                      onChange={(e) => setStudioAlsoCompress(e.target.checked)}
                      className="w-4 h-4 rounded accent-emerald-500"
                    />
                    <span>{t("conv_chk_also_compress")}</span>
                  </label>
                </div>

                {/* Context-sensitive Row for PDF Page Range / DPI / Merged Filename */}
                {(studioMode === "pdf_toolkit" || studioMode === "office_pdf") && (
                  <div className="pt-2 border-t border-[#252936] flex flex-wrap items-center gap-4">
                    {["pdf_to_jpg", "pdf_to_png", "split_extract", "pdf_to_docx"].includes(
                      studioTarget
                    ) && (
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-zinc-300">
                          {t("conv_lbl_pages")}
                        </span>
                        <input
                          type="text"
                          value={studioPages}
                          onChange={(e) => setStudioPages(e.target.value)}
                          placeholder="all, 1-3, 5"
                          className="w-32 px-2.5 py-1 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                        />
                      </div>
                    )}

                    {[
                      "images_to_single_pdf",
                      "images_to_separate_pdfs",
                      "pdf_to_jpg",
                      "pdf_to_png",
                    ].includes(studioTarget) && (
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-zinc-300">
                          {t("conv_lbl_dpi")}
                        </span>
                        <select
                          value={studioDpiLayout}
                          onChange={(e) => setStudioDpiLayout(e.target.value)}
                          className="px-3 py-1 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                        >
                          <option value="fit_150">Fit to Image Size / 150 DPI</option>
                          <option value="a4_p_300">A4 Portrait / 300 DPI (High)</option>
                          <option value="a4_l">A4 Landscape</option>
                        </select>
                      </div>
                    )}

                    {["merge_pdf", "images_to_single_pdf"].includes(studioTarget) && (
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-zinc-300">
                          {t("conv_out_filename")}
                        </span>
                        <input
                          type="text"
                          value={studioMergedName}
                          onChange={(e) => setStudioMergedName(e.target.value)}
                          className="w-56 px-2.5 py-1 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                        />
                      </div>
                    )}
                  </div>
                )}
              </div>

              {/* Converter Toolbar */}
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    onClick={() => triggerNativeBrowse("files", true)}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-[#222736] border border-zinc-700 text-xs font-semibold flex items-center gap-1.5"
                  >
                    <FilePlus2 className="w-4 h-4 text-emerald-400" />
                    <span>{t("btn_add_files")}</span>
                  </button>
                  <button
                    onClick={() => triggerNativeBrowse("folder", true)}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-[#222736] border border-zinc-700 text-xs font-semibold flex items-center gap-1.5"
                  >
                    <FolderPlus className="w-4 h-4 text-amber-400" />
                    <span>{t("btn_add_folder")}</span>
                  </button>
                  <button
                    onClick={() => moveConverterItem(-1)}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-[#222736] border border-zinc-700 text-xs font-semibold flex items-center gap-1"
                  >
                    <ArrowUp className="w-3.5 h-3.5 text-sky-400" />
                    <span>{t("conv_btn_up")}</span>
                  </button>
                  <button
                    onClick={() => moveConverterItem(1)}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-[#222736] border border-zinc-700 text-xs font-semibold flex items-center gap-1"
                  >
                    <ArrowDown className="w-3.5 h-3.5 text-sky-400" />
                    <span>{t("conv_btn_down")}</span>
                  </button>
                  <button
                    onClick={() => {
                      setStudioFiles((prev) =>
                        prev.filter((_, i) => !studioSelectedIdx.includes(i))
                      );
                      setStudioSelectedIdx([]);
                    }}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-rose-500/15 border border-zinc-700 text-xs font-semibold flex items-center gap-1.5"
                  >
                    <UserMinus className="w-4 h-4 text-rose-400" />
                    <span>{t("btn_remove_selected")}</span>
                  </button>
                  <button
                    onClick={() => {
                      setStudioFiles([]);
                      setStudioSelectedIdx([]);
                    }}
                    className="px-3 py-2 rounded-lg bg-[#181c26] hover:bg-rose-500/20 border border-zinc-700 text-xs font-semibold flex items-center gap-1.5"
                  >
                    <Trash2 className="w-4 h-4 text-rose-400" />
                    <span>{t("btn_clear_queue")}</span>
                  </button>
                </div>

                <button
                  disabled={studioRunning || studioFiles.length === 0}
                  onClick={runConverterBatch}
                  className="px-5 py-2 rounded-lg bg-gradient-to-r from-purple-500 via-indigo-500 to-emerald-400 hover:opacity-95 disabled:opacity-40 text-white font-extrabold text-xs tracking-wide flex items-center gap-2 shadow-lg shadow-purple-500/20 transition-all"
                >
                  {studioRunning ? (
                    <Loader2 className="w-4 h-4 animate-spin" />
                  ) : (
                    <Wand2 className="w-4 h-4" />
                  )}
                  <span>{t("conv_btn_run")}</span>
                </button>
              </div>

              {/* Converter Drop Zone or Table */}
              {studioFiles.length === 0 ? (
                <div
                  onDragOver={(e) => {
                    e.preventDefault();
                    setIsDragging(true);
                  }}
                  onDragLeave={() => setIsDragging(false)}
                  onDrop={(e) => handleDropFiles(e, true)}
                  onClick={() => triggerNativeBrowse("files", true)}
                  className="flex-1 min-h-[260px] rounded-2xl border-2 border-dashed border-purple-500/40 hover:border-emerald-400 bg-gradient-to-b from-[#151824]/80 to-[#11131c]/80 flex flex-col items-center justify-center p-8 text-center cursor-pointer transition-all"
                >
                  <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-purple-500/20 to-emerald-500/10 border border-purple-500/30 flex items-center justify-center mb-4">
                    <RefreshCw className="w-8 h-8 text-purple-400" />
                  </div>
                  <h3 className="text-lg font-bold text-zinc-100 mb-1">
                    {t("drop_title")}
                  </h3>
                  <p className="text-xs text-zinc-400 max-w-lg">
                    {t("drop_subtitle")}
                  </p>
                </div>
              ) : (
                <div className="flex-1 overflow-auto rounded-xl border border-[#252936] bg-[#141720]/90">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead className="sticky top-0 bg-[#191d28] border-b border-[#282d3e] text-zinc-300 uppercase text-[11px] font-bold">
                      <tr>
                        <th className="py-3 px-4 w-12">#</th>
                        <th className="py-3 px-4">{t("col_file")}</th>
                        <th className="py-3 px-4">{t("col_category")}</th>
                        <th className="py-3 px-4">{t("col_orig_size")}</th>
                        <th className="py-3 px-4">{t("col_status")}</th>
                        <th className="py-3 px-4">Output</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#1f2330]">
                      {studioFiles.map((item, idx) => {
                        const isSel = studioSelectedIdx.includes(idx);
                        return (
                          <tr
                            key={item.path}
                            onClick={() => setStudioSelectedIdx([idx])}
                            onDoubleClick={() =>
                              openInExplorer(
                                item.output !== "—" ? item.output : item.path,
                                true
                              )
                            }
                            className={`cursor-pointer transition-colors ${
                              isSel
                                ? "bg-purple-500/20 font-medium"
                                : "hover:bg-white/[0.04]"
                            }`}
                          >
                            <td className="py-2.5 px-4 text-zinc-400">{idx + 1}</td>
                            <td className="py-2.5 px-4 text-zinc-100 font-medium">
                              {item.name}
                            </td>
                            <td className="py-2.5 px-4 uppercase text-zinc-400">
                              {item.ext}
                            </td>
                            <td className="py-2.5 px-4 text-zinc-300">
                              {item.size_fmt}
                            </td>
                            <td className="py-2.5 px-4">
                              <span
                                className={`px-2 py-0.5 rounded text-[11px] font-bold ${
                                  item.ok === true
                                    ? "bg-emerald-500/15 text-emerald-400"
                                    : item.ok === false
                                    ? "bg-rose-500/15 text-rose-400"
                                    : "bg-zinc-800 text-zinc-300"
                                }`}
                              >
                                {item.status}
                              </span>
                            </td>
                            <td className="py-2.5 px-4 text-zinc-400 truncate max-w-xs">
                              {item.output}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {/* ----------------------------------------------------------------
              PAGE 3: 3-COLUMN EQUAL-HEIGHT ADVANCED SETTINGS PANEL
             ---------------------------------------------------------------- */}
          {activeNav === "settings" && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 items-stretch animate-fadeIn">
              {/* Card 1: Video */}
              <div className="p-5 rounded-xl bg-[#151821]/95 border border-[#252936] flex flex-col justify-between space-y-4 shadow-lg">
                <div className="space-y-3.5">
                  <div className="flex items-center gap-2.5 pb-2.5 border-b border-[#252936]">
                    <Film className="w-4 h-4 text-emerald-400" />
                    <h3 className="text-sm font-bold text-emerald-400">
                      {t("grp_video")}
                    </h3>
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_video_codec")} tip={t("tip_video_codec")} />
                    <select
                      value={settings.video_codec || "hevc"}
                      onChange={(e) => updateSetting({ video_codec: e.target.value })}
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    >
                      <option value="hevc">H.265 / HEVC (Best Size)</option>
                      <option value="h264">H.264 / AVC (Universal)</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_video_cq")} tip={t("tip_video_cq")} />
                    <input
                      type="number"
                      min={18}
                      max={35}
                      value={settings.video_cq ?? 24}
                      onChange={(e) =>
                        updateSetting({ video_cq: Number(e.target.value) })
                      }
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    />
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_video_preset")} tip={t("tip_video_preset")} />
                    <select
                      value={settings.video_preset || "balanced"}
                      onChange={(e) => updateSetting({ video_preset: e.target.value })}
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    >
                      <option value="fast">Fast (Cepat / p3)</option>
                      <option value="balanced">Balanced (Ideal / p5)</option>
                      <option value="high_efficiency">High Efficiency (Padat / p7)</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_video_res")} tip={t("tip_video_res")} />
                    <select
                      value={settings.video_max_res || "original"}
                      onChange={(e) => updateSetting({ video_max_res: e.target.value })}
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    >
                      <option value="original">Original Resolution</option>
                      <option value="8k">Max 8K UHD (7680×4320)</option>
                      <option value="4k">Max 4K UHD (3840×2160)</option>
                      <option value="2k">Max 2K QHD (2560×1440)</option>
                      <option value="1080p">Max 1080p Full HD</option>
                      <option value="720p">Max 720p HD</option>
                      <option value="480p">Max 480p SD</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_video_fps")} tip={t("tip_video_fps")} />
                    <select
                      value={settings.video_max_fps || "original"}
                      onChange={(e) => updateSetting({ video_max_fps: e.target.value })}
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    >
                      <option value="original">Original FPS</option>
                      <option value="60">Max 60 FPS</option>
                      <option value="30">Max 30 FPS (Hemat)</option>
                      <option value="24">Max 24 FPS (Cinema)</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_video_audio")} tip={t("tip_video_audio")} />
                    <select
                      value={settings.video_audio_mode || "aac_128k"}
                      onChange={(e) =>
                        updateSetting({ video_audio_mode: e.target.value })
                      }
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    >
                      <option value="aac_128k">AAC 128 kbps (Ideal)</option>
                      <option value="aac_192k">AAC 192 kbps (High)</option>
                      <option value="copy">Copy Original Audio</option>
                      <option value="mute">Mute (Remove Audio)</option>
                    </select>
                  </div>

                  <div className="pt-1 space-y-2">
                    <label className="flex items-center gap-2 text-xs text-zinc-200 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={settings.video_force_mp4 ?? false}
                        onChange={(e) =>
                          updateSetting({ video_force_mp4: e.target.checked })
                        }
                        className="w-4 h-4 rounded accent-emerald-500"
                      />
                      <span>{t("chk_video_force_mp4")}</span>
                    </label>
                    <label
                      title={t("tip_eco_cpu")}
                      className="flex items-center gap-2 text-xs text-emerald-300 cursor-pointer"
                    >
                      <input
                        type="checkbox"
                        checked={settings.eco_cpu_mode ?? false}
                        onChange={(e) =>
                          updateSetting({ eco_cpu_mode: e.target.checked })
                        }
                        className="w-4 h-4 rounded accent-emerald-500"
                      />
                      <span>{t("chk_eco_cpu")}</span>
                    </label>
                  </div>
                </div>
              </div>

              {/* Card 2: Photo & Images */}
              <div className="p-5 rounded-xl bg-[#151821]/95 border border-[#252936] flex flex-col justify-between space-y-4 shadow-lg">
                <div className="space-y-3.5">
                  <div className="flex items-center gap-2.5 pb-2.5 border-b border-[#252936]">
                    <ImageIcon className="w-4 h-4 text-sky-400" />
                    <h3 className="text-sm font-bold text-sky-400">
                      {t("grp_photo")}
                    </h3>
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_photo_mode")} tip={t("tip_photo_mode")} />
                    <select
                      value={settings.photo_mode || "quality"}
                      onChange={(e) => updateSetting({ photo_mode: e.target.value })}
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    >
                      <option value="quality">{t("photo_mode_quality")}</option>
                      <option value="target_range">{t("photo_mode_target")}</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_photo_quality")} tip={t("tip_photo_quality")} />
                    <input
                      type="number"
                      min={1}
                      max={100}
                      disabled={settings.photo_mode === "target_range"}
                      value={settings.photo_quality ?? 80}
                      onChange={(e) =>
                        updateSetting({ photo_quality: Number(e.target.value) })
                      }
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] disabled:opacity-40 border border-zinc-700 text-xs text-zinc-100"
                    />
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_photo_min_mb")} tip={t("tip_photo_mode")} />
                    <input
                      type="number"
                      step={0.1}
                      min={0.05}
                      max={50}
                      disabled={settings.photo_mode !== "target_range"}
                      value={settings.photo_min_mb ?? 1.0}
                      onChange={(e) =>
                        updateSetting({ photo_min_mb: Number(e.target.value) })
                      }
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] disabled:opacity-40 border border-zinc-700 text-xs text-zinc-100"
                    />
                  </div>

                  <div className="grid grid-cols-[150px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_photo_max_mb")} tip={t("tip_photo_mode")} />
                    <input
                      type="number"
                      step={0.1}
                      min={0.1}
                      max={100}
                      disabled={settings.photo_mode !== "target_range"}
                      value={settings.photo_max_mb ?? 2.0}
                      onChange={(e) =>
                        updateSetting({ photo_max_mb: Number(e.target.value) })
                      }
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] disabled:opacity-40 border border-zinc-700 text-xs text-zinc-100"
                    />
                  </div>

                  <div className="pt-2 space-y-2.5">
                    <label className="flex items-center gap-2 text-xs text-zinc-200 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={settings.photo_convert_heic_to_jpg ?? true}
                        onChange={(e) =>
                          updateSetting({
                            photo_convert_heic_to_jpg: e.target.checked,
                          })
                        }
                        className="w-4 h-4 rounded accent-emerald-500"
                      />
                      <span>{t("chk_heic_to_jpg")}</span>
                    </label>
                    <label
                      title={t("tip_png_quant")}
                      className="flex items-center gap-2 text-xs text-zinc-200 cursor-pointer"
                    >
                      <input
                        type="checkbox"
                        checked={settings.photo_smart_png_quant ?? true}
                        onChange={(e) =>
                          updateSetting({
                            photo_smart_png_quant: e.target.checked,
                          })
                        }
                        className="w-4 h-4 rounded accent-emerald-500"
                      />
                      <span>{t("chk_png_quant")}</span>
                    </label>
                  </div>
                </div>
              </div>

              {/* Card 3: Documents, Audio & GIF */}
              <div className="p-5 rounded-xl bg-[#151821]/95 border border-[#252936] flex flex-col justify-between space-y-4 shadow-lg">
                <div className="space-y-3.5">
                  <div className="flex items-center gap-2.5 pb-2.5 border-b border-[#252936]">
                    <FileText className="w-4 h-4 text-amber-400" />
                    <h3 className="text-sm font-bold text-amber-400">
                      {t("grp_pdf_office")}
                    </h3>
                  </div>

                  <div className="grid grid-cols-[155px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_pdf_preset")} tip={t("tip_pdf_preset")} />
                    <select
                      value={settings.pdf_preset || "balanced"}
                      onChange={(e) => updateSetting({ pdf_preset: e.target.value })}
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    >
                      <option value="high">{t("pdf_high")}</option>
                      <option value="balanced">{t("pdf_balanced")}</option>
                      <option value="extreme">{t("pdf_extreme")}</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[155px_1fr] items-center gap-2">
                    <InfoLabel
                      label={t("lbl_office_quality")}
                      tip={t("tip_office_quality")}
                    />
                    <input
                      type="number"
                      min={20}
                      max={95}
                      value={settings.office_image_quality ?? 78}
                      onChange={(e) =>
                        updateSetting({
                          office_image_quality: Number(e.target.value),
                        })
                      }
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    />
                  </div>

                  <div className="grid grid-cols-[155px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_audio_bitrate")} tip={t("tip_audio_gif")} />
                    <input
                      type="number"
                      step={32}
                      min={64}
                      max={320}
                      value={settings.audio_bitrate_kbps ?? 128}
                      onChange={(e) =>
                        updateSetting({
                          audio_bitrate_kbps: Number(e.target.value),
                        })
                      }
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    />
                  </div>

                  <div className="grid grid-cols-[155px_1fr] items-center gap-2">
                    <InfoLabel label={t("lbl_gif_width")} tip={t("tip_audio_gif")} />
                    <input
                      type="number"
                      step={80}
                      min={240}
                      max={1920}
                      value={settings.gif_max_width ?? 800}
                      onChange={(e) =>
                        updateSetting({ gif_max_width: Number(e.target.value) })
                      }
                      className="w-full px-3 py-1.5 rounded-lg bg-[#1c202b] border border-zinc-700 text-xs text-zinc-100"
                    />
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* ----------------------------------------------------------------
              PAGE 4: ACTIVITY LOGS
             ---------------------------------------------------------------- */}
          {activeNav === "logs" && (
            <div className="h-full rounded-xl bg-[#090b10] border border-[#252936] p-4 font-mono text-xs text-emerald-400 overflow-y-auto space-y-1">
              {(appState?.logs || []).length === 0 ? (
                <div className="text-zinc-500">No activity logs yet...</div>
              ) : (
                (appState?.logs || []).map((line: string, idx: number) => (
                  <div key={idx} className="leading-relaxed">
                    {line}
                  </div>
                ))
              )}
            </div>
          )}
        </main>
      </div>

      {/* ====================================================================
          RIGHT-CLICK CONTEXT MENU
         ==================================================================== */}
      {ctxMenu.visible && (
        <div
          style={{ top: ctxMenu.y, left: ctxMenu.x }}
          className="fixed z-50 w-64 py-1.5 rounded-xl bg-[#181b24]/95 backdrop-blur-xl border border-zinc-700 shadow-2xl text-xs text-zinc-100"
        >
          <button
            onClick={() => {
              const it = queue.find((q) => q.id === ctxMenu.clickedId);
              if (it) openPreviewForItem(it);
            }}
            className="w-full px-3.5 py-2 hover:bg-emerald-500/20 flex items-center gap-2.5 text-left"
          >
            <Eye className="w-4 h-4 text-emerald-400" />
            <span>{t("ctx_preview")}</span>
          </button>
          <button
            onClick={() => requestStartBatch(selectedIds)}
            className="w-full px-3.5 py-2 hover:bg-amber-500/20 flex items-center gap-2.5 text-left font-semibold text-amber-300"
          >
            <Bolt className="w-4 h-4 text-amber-400" />
            <span>
              {t("ctx_compress_selected", { count: selectedIds.length })}
            </span>
          </button>
          <button
            onClick={() => performQueueAction("reset_pending", selectedIds)}
            className="w-full px-3.5 py-2 hover:bg-sky-500/20 flex items-center gap-2.5 text-left"
          >
            <RotateCcw className="w-4 h-4 text-sky-400" />
            <span>{t("ctx_reset_pending")}</span>
          </button>
          <div className="my-1 border-t border-zinc-700/80" />
          <button
            onClick={() => {
              const it = queue.find((q) => q.id === ctxMenu.clickedId);
              if (it) openInExplorer(it.file_path, true);
            }}
            className="w-full px-3.5 py-2 hover:bg-white/10 flex items-center gap-2.5 text-left"
          >
            <FolderOpen className="w-4 h-4 text-emerald-400" />
            <span>{t("ctx_open_source_dir")}</span>
          </button>
          <button
            onClick={() => {
              const it = queue.find((q) => q.id === ctxMenu.clickedId);
              if (it?.output_path) openInExplorer(it.output_path, true);
            }}
            className="w-full px-3.5 py-2 hover:bg-white/10 flex items-center gap-2.5 text-left"
          >
            <CheckCircle2 className="w-4 h-4 text-teal-400" />
            <span>{t("ctx_open_output_dir")}</span>
          </button>
          <div className="my-1 border-t border-zinc-700/80" />
          <button
            onClick={() => setSelectedIds(queue.map((q) => q.id))}
            className="w-full px-3.5 py-2 hover:bg-white/10 flex items-center gap-2.5 text-left"
          >
            <ListChecks className="w-4 h-4 text-zinc-400" />
            <span>{t("ctx_select_all")}</span>
          </button>
          <button
            onClick={() => performQueueAction("remove_selected", selectedIds)}
            className="w-full px-3.5 py-2 hover:bg-rose-500/20 text-rose-300 flex items-center gap-2.5 text-left"
          >
            <Trash2 className="w-4 h-4 text-rose-400" />
            <span>{t("ctx_remove_selected")}</span>
          </button>
        </div>
      )}

      {/* ====================================================================
          MODAL 1: ON-DEMAND FILE PREVIEW WITH PREV / NEXT NAVIGATION
         ==================================================================== */}
      {previewModal.open && (
        <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-md flex items-center justify-center p-6">
          <div className="w-full max-w-4xl rounded-2xl bg-[#13161f] border border-zinc-700/80 shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
            <div className="px-5 py-3.5 border-b border-zinc-800 flex items-center justify-between">
              <div className="flex items-center gap-2.5 min-w-0">
                <Eye className="w-4 h-4 text-emerald-400 shrink-0" />
                <h3 className="text-sm font-bold text-zinc-100 truncate">
                  {previewModal.data?.name || "Preview"}
                </h3>
              </div>
              <div className="flex items-center gap-3">
                <span className="px-2.5 py-0.5 rounded bg-amber-500/15 border border-amber-500/40 text-amber-300 text-xs font-bold">
                  {previewModal.index + 1} / {previewModal.items.length}
                </span>
                <button
                  onClick={() =>
                    setPreviewModal((p) => ({ ...p, open: false }))
                  }
                  className="p-1 rounded-lg hover:bg-zinc-800 text-zinc-400 hover:text-white"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            {previewModal.data?.meta && (
              <div className="px-5 py-2 bg-[#0d0f16] border-b border-zinc-800/80 text-xs text-zinc-400 flex items-center justify-between">
                <span>{previewModal.data.meta}</span>
                {previewModal.data.item?.saved_fmt &&
                  previewModal.data.item.saved_fmt !== "—" && (
                    <span className="text-emerald-400 font-bold">
                      Saved: {previewModal.data.item.saved_fmt}
                    </span>
                  )}
              </div>
            )}

            <div className="flex-1 min-h-[360px] bg-[#080a0f] flex flex-col items-center justify-center p-4 relative overflow-auto">
              {previewModal.loading ? (
                <Loader2 className="w-8 h-8 text-emerald-400 animate-spin" />
              ) : previewModal.data?.data_url ? (
                <img
                  src={previewModal.data.data_url}
                  alt="Preview"
                  className="max-h-[58vh] max-w-full object-contain rounded-lg shadow-lg"
                />
              ) : (
                <FileText className="w-16 h-16 text-zinc-600" />
              )}

              {previewModal.data?.can_play && (
                <button
                  onClick={() =>
                    openInExplorer(previewModal.data.path, false, true)
                  }
                  className="mt-4 px-4 py-2 rounded-lg bg-emerald-500 hover:bg-emerald-400 text-zinc-950 font-bold text-xs flex items-center gap-2 shadow-lg"
                >
                  <Play className="w-4 h-4 fill-zinc-950" />
                  <span>{t("preview_play_video")}</span>
                </button>
              )}
            </div>

            <div className="px-5 py-3 border-t border-zinc-800 flex items-center justify-between bg-[#13161f]">
              <div className="flex items-center gap-2">
                <button
                  disabled={previewModal.index <= 0}
                  onClick={() => navigatePreview(-1)}
                  className="px-3.5 py-1.5 rounded-lg bg-zinc-800 hover:bg-zinc-700 disabled:opacity-40 text-xs font-semibold flex items-center gap-1"
                >
                  <ChevronLeft className="w-4 h-4" />
                  <span>{t("preview_prev")}</span>
                </button>
                <button
                  disabled={
                    previewModal.index >= previewModal.items.length - 1
                  }
                  onClick={() => navigatePreview(1)}
                  className="px-3.5 py-1.5 rounded-lg bg-zinc-800 hover:bg-zinc-700 disabled:opacity-40 text-xs font-semibold flex items-center gap-1"
                >
                  <span>{t("preview_next")}</span>
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
              <button
                onClick={() => setPreviewModal((p) => ({ ...p, open: false }))}
                className="px-4 py-1.5 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-xs font-semibold"
              >
                {t("btn_close")}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ====================================================================
          MODAL 2: STRICT 2-FACTOR LOCALIZED OVERWRITE CONFIRMATION
         ==================================================================== */}
      {overwriteModal.open && (
        <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-md flex items-center justify-center p-6">
          <div className="w-full max-w-lg rounded-2xl bg-[#141720] border border-rose-500/50 shadow-2xl p-6 space-y-4">
            <div className="flex items-center gap-3 p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-rose-300 font-bold text-sm">
              <TriangleAlert className="w-5 h-5 text-rose-400 shrink-0" />
              <span>{t("confirm_title")}</span>
            </div>

            <p className="text-xs text-zinc-300 whitespace-pre-line leading-relaxed">
              {t("confirm_msg")}
            </p>

            <label className="flex items-center gap-2.5 text-xs font-semibold text-amber-300 cursor-pointer">
              <input
                type="checkbox"
                checked={overwriteModal.checked}
                onChange={(e) =>
                  setOverwriteModal((p) => ({ ...p, checked: e.target.checked }))
                }
                className="w-4 h-4 rounded accent-rose-500"
              />
              <span>{t("confirm_checkbox")}</span>
            </label>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-zinc-200">
                {t("confirm_input_label", { keyword: expectedKeyword })}
              </label>
              <input
                type="text"
                value={overwriteModal.typedWord}
                onChange={(e) =>
                  setOverwriteModal((p) => ({
                    ...p,
                    typedWord: e.target.value,
                  }))
                }
                placeholder={expectedKeyword}
                className="w-full px-3 py-2 rounded-lg bg-[#0d0f15] border-2 border-rose-500/70 text-center font-extrabold tracking-widest text-sm text-white focus:outline-none"
              />
            </div>

            <div className="flex items-center justify-end gap-2.5 pt-2">
              <button
                onClick={() =>
                  setOverwriteModal({
                    open: false,
                    onlyIds: null,
                    checked: false,
                    typedWord: "",
                  })
                }
                className="px-4 py-2 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-xs font-semibold"
              >
                {t("confirm_btn_cancel")}
              </button>
              <button
                disabled={!overwriteValid}
                onClick={() =>
                  executeStartBatch(
                    overwriteModal.onlyIds,
                    overwriteModal.typedWord
                  )
                }
                className="px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-500 disabled:opacity-40 text-white font-bold text-xs flex items-center gap-1.5"
              >
                <Flame className="w-4 h-4" />
                <span>{t("confirm_btn_proceed")}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ====================================================================
          MODAL 3: BATCH COMPLETION SUMMARY & ABOUT / COMMUNITY SUPPORT
         ==================================================================== */}
      {(aboutModalOpen || batchState.last_summary) && (
        <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-md flex items-center justify-center p-6">
          <div className="w-full max-w-xl rounded-2xl bg-[#141720] border border-zinc-700 shadow-2xl p-6 space-y-4">
            {batchState.last_summary && (
              <div className="p-4 rounded-xl bg-emerald-500/15 border border-emerald-500/40 space-y-1.5">
                <div className="flex items-center gap-2 text-emerald-300 font-extrabold text-sm">
                  <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                  <span>
                    {t("summary_headline", {
                      saved: batchState.last_summary.saved_fmt,
                      percent: batchState.last_summary.saved_percent,
                      seconds: batchState.last_summary.elapsed_seconds,
                    })}
                  </span>
                </div>
                <p className="text-xs text-zinc-300 whitespace-pre-line">
                  {t("summary_details", {
                    total: batchState.last_summary.total_files,
                    done: batchState.last_summary.done_count,
                    skipped: batchState.last_summary.skipped_count,
                    failed: batchState.last_summary.failed_count,
                    orig_size: batchState.last_summary.orig_fmt,
                    new_size: batchState.last_summary.new_fmt,
                  })}
                </p>
              </div>
            )}

            <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/35 space-y-2.5">
              <div className="flex items-center gap-2 text-amber-300 font-bold text-sm">
                <Award className="w-5 h-5 text-amber-400" />
                <span>
                  {t("footer_lifetime", {
                    saved: lifeStats.lifetime_saved_fmt || "0 B",
                    count: lifeStats.total_files_compressed || 0,
                  })}
                </span>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-[11px] text-zinc-300">
                <div>🎬 Video: {lifeStats.video_saved_fmt || "0 B"}</div>
                <div>🖼️ Photo: {lifeStats.photo_saved_fmt || "0 B"}</div>
                <div>📄 PDF: {lifeStats.pdf_saved_fmt || "0 B"}</div>
                <div>📊 Office: {lifeStats.office_saved_fmt || "0 B"}</div>
                <div>🎵 Audio/GIF: {lifeStats.audio_gif_saved_fmt || "0 B"}</div>
              </div>
            </div>

            <p className="text-xs text-zinc-300 leading-relaxed whitespace-pre-line">
              {t("summary_support_pitch")}
            </p>

            <div className="flex flex-wrap items-center gap-2.5">
              <a
                href={
                  appState?.support_info?.primary_url ||
                  "https://saweria.co/sawit"
                }
                target="_blank"
                rel="noreferrer"
                className="flex-1 py-2.5 px-4 rounded-xl bg-gradient-to-r from-amber-500 to-amber-400 hover:from-amber-400 hover:to-yellow-300 text-zinc-950 font-extrabold text-xs flex items-center justify-center gap-2 shadow-lg"
              >
                <Coffee className="w-4 h-4" />
                <span>{t("btn_support")}</span>
              </a>
              <a
                href={
                  appState?.support_info?.secondary_url ||
                  "https://trakteer.id/sawit"
                }
                target="_blank"
                rel="noreferrer"
                className="py-2.5 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs flex items-center gap-1.5"
              >
                <Heart className="w-4 h-4" />
                <span>
                  {appState?.support_info?.secondary_name || "Trakteer / Sponsors"}
                </span>
              </a>
              <a
                href={
                  appState?.support_info?.github_url ||
                  "https://github.com/gfrnvibes/sawit-compressor"
                }
                target="_blank"
                rel="noreferrer"
                className="py-2.5 px-3.5 rounded-xl bg-zinc-800 hover:bg-zinc-700 text-zinc-100 font-semibold text-xs flex items-center gap-1.5"
              >
                <Github className="w-4 h-4" />
                <span>GitHub</span>
              </a>
            </div>

            <div className="flex justify-end pt-2">
              <button
                onClick={async () => {
                  setAboutModalOpen(false);
                  if (batchState.last_summary) {
                    await fetch(`${apiBase}/api/batch/dismiss-summary`, {
                      method: "POST",
                    });
                    fetchState();
                  }
                }}
                className="px-5 py-2 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-xs font-bold"
              >
                {t("btn_close")}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

/* ============================================================================
   SUB-COMPONENTS: SIDEBAR BUTTON, BENTO CARD, STATUS BADGE
   ============================================================================ */

function SidebarBtn({
  active,
  onClick,
  icon,
  label,
  badge,
  badgeColor = "emerald",
}: {
  active: boolean;
  onClick: () => void;
  icon: React.ReactNode;
  label: string;
  badge?: string;
  badgeColor?: "emerald" | "purple" | "sky" | "rose" | "amber";
}) {
  const badgeStyles: Record<string, string> = {
    emerald: "bg-emerald-500/15 text-emerald-400 border-emerald-500/35",
    purple: "bg-purple-500/15 text-purple-400 border-purple-500/35",
    sky: "bg-sky-500/15 text-sky-400 border-sky-500/35",
    rose: "bg-rose-500/15 text-rose-400 border-rose-500/35",
    amber: "bg-amber-500/15 text-amber-400 border-amber-500/35",
  };

  return (
    <button
      onClick={onClick}
      className={`w-full px-3 py-2 rounded-lg flex items-center justify-between text-xs transition-all duration-150 group ${
        active
          ? "bg-gradient-to-r from-emerald-500/20 via-[#222633] to-transparent text-white font-bold border-l-[3px] border-emerald-400 shadow-sm"
          : "text-zinc-400 hover:text-zinc-100 hover:bg-white/[0.04] font-medium"
      }`}
    >
      <div className="flex items-center gap-2.5 truncate">
        <span className="group-hover:scale-110 transition-transform">{icon}</span>
        <span className="truncate">{label}</span>
      </div>
      {badge && (
        <span
          className={`text-[9px] font-extrabold px-1.5 py-0.5 rounded border ${badgeStyles[badgeColor]}`}
        >
          {badge}
        </span>
      )}
    </button>
  );
}

function BentoCard({
  title,
  desc,
  badge,
  accent,
  icon,
  onClick,
}: {
  title: string;
  desc: string;
  badge: string;
  accent: "emerald" | "purple" | "sky" | "rose" | "teal" | "amber";
  icon: React.ReactNode;
  onClick: () => void;
}) {
  const accentMap: Record<
    string,
    { box: string; badge: string; glow: string }
  > = {
    emerald: {
      box: "bg-emerald-500/15 border-emerald-500/40",
      badge: "bg-emerald-500/15 text-emerald-300 border-emerald-500/35",
      glow: "hover:border-emerald-500/70 from-emerald-500/[0.07]",
    },
    purple: {
      box: "bg-purple-500/15 border-purple-500/40",
      badge: "bg-purple-500/15 text-purple-300 border-purple-500/35",
      glow: "hover:border-purple-500/70 from-purple-500/[0.07]",
    },
    sky: {
      box: "bg-sky-500/15 border-sky-500/40",
      badge: "bg-sky-500/15 text-sky-300 border-sky-500/35",
      glow: "hover:border-sky-500/70 from-sky-500/[0.07]",
    },
    rose: {
      box: "bg-rose-500/15 border-rose-500/40",
      badge: "bg-rose-500/15 text-rose-300 border-rose-500/35",
      glow: "hover:border-rose-500/70 from-rose-500/[0.07]",
    },
    teal: {
      box: "bg-teal-500/15 border-teal-500/40",
      badge: "bg-teal-500/15 text-teal-300 border-teal-500/35",
      glow: "hover:border-teal-500/70 from-teal-500/[0.07]",
    },
    amber: {
      box: "bg-amber-500/15 border-amber-500/40",
      badge: "bg-amber-500/15 text-amber-300 border-amber-500/35",
      glow: "hover:border-amber-500/70 from-amber-500/[0.07]",
    },
  };

  const st = accentMap[accent];

  return (
    <div
      onClick={onClick}
      className={`group bento-card-glow p-5 rounded-xl bg-gradient-to-br ${st.glow} via-[#161922] to-[#14171f] border border-[#262a36] cursor-pointer flex flex-col justify-between min-h-[146px]`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <div
            className={`w-10 h-10 rounded-lg border flex items-center justify-center shrink-0 group-hover:scale-105 transition-transform ${st.box}`}
          >
            {icon}
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <h3 className="text-sm font-extrabold tracking-wider text-zinc-100 group-hover:text-white">
              {title}
            </h3>
            <span
              className={`text-[9px] font-extrabold px-1.5 py-0.5 rounded border ${st.badge}`}
            >
              {badge}
            </span>
          </div>
        </div>

        <div className="w-7 h-7 rounded-md border border-zinc-700/80 group-hover:border-emerald-400/70 bg-zinc-900/60 flex items-center justify-center shrink-0 transition-colors">
          <ArrowRight className="w-3.5 h-3.5 text-zinc-400 group-hover:text-emerald-300 group-hover:translate-x-0.5 transition-all" />
        </div>
      </div>

      <p className="mt-3 text-xs text-zinc-400 group-hover:text-zinc-300 leading-relaxed">
        {desc}
      </p>
    </div>
  );
}

function StatusBadge({
  status,
  message,
  t,
}: {
  status: string;
  message: string;
  t: (k: string) => string;
}) {
  if (status === "DONE") {
    return (
      <span className="inline-flex items-center gap-1.5 text-emerald-400 font-semibold">
        <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />
        <span>
          {t("status_done")} {message ? `(${message})` : ""}
        </span>
      </span>
    );
  }
  if (status === "PROCESSING") {
    return (
      <span className="inline-flex items-center gap-1.5 text-sky-400 font-semibold">
        <Loader2 className="w-3.5 h-3.5 animate-spin shrink-0" />
        <span>{t("status_processing")}</span>
      </span>
    );
  }
  if (status === "SKIPPED") {
    return (
      <span className="inline-flex items-center gap-1.5 text-amber-400 font-semibold">
        <Forward className="w-3.5 h-3.5 shrink-0" />
        <span>
          {t("status_skipped")} {message ? `- ${message}` : ""}
        </span>
      </span>
    );
  }
  if (status === "FAILED") {
    return (
      <span className="inline-flex items-center gap-1.5 text-rose-400 font-semibold">
        <XCircle className="w-3.5 h-3.5 shrink-0" />
        <span>
          {t("status_failed")} {message ? `: ${message}` : ""}
        </span>
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 text-zinc-400">
      <Clock className="w-3.5 h-3.5 shrink-0" />
      <span>{t("status_pending")}</span>
    </span>
  );
}
