"use client";

import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import {
  ArrowDown,
  ArrowRight,
  ArrowUp,
  Award,
  Bolt,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  CloudUpload,
  Coffee,
  Download,
  ExternalLink,
  Eye,
  FilePlus2,
  FileSpreadsheet,
  FileText,
  Film,
  Flame,
  FolderOpen,
  FolderPlus,
  Gem,
  Github,
  Globe,
  GripVertical,
  HardDrive,
  Heart,
  Home,
  Image as ImageIcon,
  Layers,
  ListChecks,
  Loader2,
  Moon,
  Music,
  Pause,
  Play,
  RefreshCw,
  RotateCcw,
  ShieldCheck,
  Sliders,
  Square,
  Sun,
  Terminal,
  Trash2,
  TriangleAlert,
  UserMinus,
  Wand2,
  X,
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

const _VIDEO_EXTS = [".mp4", ".mov", ".mkv", ".avi", ".webm", ".wmv", ".flv", ".ts", ".mts", ".m2ts", ".3gp"];
const _AUDIO_EXTS = [".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".opus"];
const _IMAGE_EXTS = [".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".avif", ".bmp", ".tiff", ".tif", ".gif"];
const _OFFICE_EXTS = [".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls", ".odt", ".ods", ".odp"];

const STUDIO_ALLOWED_EXTS: Record<string, string[]> = {
  mp4: _VIDEO_EXTS,
  mkv: _VIDEO_EXTS,
  mov: _VIDEO_EXTS,
  webm: _VIDEO_EXTS,
  avi: _VIDEO_EXTS,
  gif: _VIDEO_EXTS,
  mp3: [..._VIDEO_EXTS, ..._AUDIO_EXTS],
  wav: [..._VIDEO_EXTS, ..._AUDIO_EXTS],
  flac: [..._VIDEO_EXTS, ..._AUDIO_EXTS],
  m4a: [..._VIDEO_EXTS, ..._AUDIO_EXTS],
  ogg: [..._VIDEO_EXTS, ..._AUDIO_EXTS],
  webp: _IMAGE_EXTS,
  jpg: _IMAGE_EXTS,
  png: _IMAGE_EXTS,
  avif: _IMAGE_EXTS,
  tiff: _IMAGE_EXTS,
  bmp: _IMAGE_EXTS,
  ico: _IMAGE_EXTS,
  merge_pdf: [".pdf"],
  images_to_single_pdf: _IMAGE_EXTS.filter((e) => e !== ".gif"),
  images_to_separate_pdfs: _IMAGE_EXTS.filter((e) => e !== ".gif"),
  pdf_to_jpg: [".pdf"],
  pdf_to_png: [".pdf"],
  split_extract: [".pdf"],
  split_all: [".pdf"],
  pdf_to_docx: [".pdf"],
  office_to_pdf: _OFFICE_EXTS,
};

const getExtDot = (nameOrPath: string): string => {
  const idx = nameOrPath.lastIndexOf(".");
  return idx >= 0 ? nameOrPath.slice(idx).toLowerCase() : "";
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

// Top-level InfoLabel so 900ms state polling never unmounts/flickers hovered tooltips,
// and Portal + fixed positioning keeps tooltips above the sticky top bar.
const InfoLabel = React.memo(function InfoLabel({
  label,
  tip,
  isLight = false,
}: {
  label: string;
  tip: string;
  isLight?: boolean;
}) {
  const badgeRef = useRef<HTMLSpanElement | null>(null);
  const [hoverPos, setHoverPos] = useState<{
    top: number;
    left: number;
    placement: "top" | "bottom";
  } | null>(null);

  const showTooltip = () => {
    const el = badgeRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const placement: "top" | "bottom" = rect.top < 170 ? "bottom" : "top";
    const top = placement === "bottom" ? rect.bottom + 8 : rect.top - 8;
    const left = Math.min(Math.max(12, rect.left), window.innerWidth - 304);
    setHoverPos({ top, left, placement });
  };

  return (
    <div
      className={`flex items-center gap-1.5 text-sm font-medium ${
        isLight ? "text-slate-700" : "text-zinc-200"
      }`}
    >
      <span>{label}</span>
      {tip && (
        <div
          className="relative inline-flex items-center"
          onMouseEnter={showTooltip}
          onMouseLeave={() => setHoverPos(null)}
        >
          <span
            ref={badgeRef}
            className={`w-4 h-4 rounded-full border text-[11px] font-bold inline-flex items-center justify-center cursor-help transition-colors ${
              isLight
                ? "bg-emerald-100 border-emerald-400 text-emerald-800 hover:bg-emerald-600 hover:text-white"
                : "bg-emerald-500/15 border-emerald-500/40 text-emerald-400 hover:bg-emerald-500 hover:text-zinc-950"
            }`}
          >
            ?
          </span>
          {hoverPos &&
            typeof document !== "undefined" &&
            createPortal(
              <div
                style={{
                  top: hoverPos.top,
                  left: hoverPos.left,
                  transform:
                    hoverPos.placement === "top" ? "translateY(-100%)" : "none",
                }}
                className={`pointer-events-none fixed z-[9999] w-72 p-3 rounded-xl border text-xs leading-relaxed shadow-2xl whitespace-pre-line ${
                  isLight
                    ? "bg-slate-900 text-slate-100 border-slate-700"
                    : "bg-zinc-900/95 backdrop-blur-md border-emerald-500/40 text-zinc-200"
                }`}
              >
                {tip}
              </div>,
              document.body
            )}
        </div>
      )}
    </div>
  );
});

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
  const [studioMergeLayout, setStudioMergeLayout] = useState<string>("fit_width");
  const [studioMergedName, setStudioMergedName] = useState<string>("SawIt_Merged_Output.pdf");
  const [studioFiles, setStudioFiles] = useState<ConverterItem[]>([]);
  const [studioSelectedIdx, setStudioSelectedIdx] = useState<number[]>([]);
  const [studioRunning, setStudioRunning] = useState<boolean>(false);

  // Attach Progress & Menu Validation Notice & Row Drag-Reorder State
  const [attachProgress, setAttachProgress] = useState<{
    active: boolean;
    label: string;
    processed: number;
    total: number;
    pct: number;
  } | null>(null);
  const [studioNotice, setStudioNotice] = useState<string | null>(null);
  const [dragRow, setDragRow] = useState<{
    scope: "compress" | "studio";
    index: number;
  } | null>(null);
  const [dragOverIdx, setDragOverIdx] = useState<number | null>(null);

  // Auto-Updater State
  const [updateInfo, setUpdateInfo] = useState<any>(null);
  const [checkingUpdate, setCheckingUpdate] = useState<boolean>(false);
  const [updateProgress, setUpdateProgress] = useState<{
    state: string;
    progress_pct: number;
    downloaded_fmt: string;
    total_fmt: string;
    message: string;
  } | null>(null);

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

  const checkForUpdates = async (silent: boolean = false) => {
    if (!silent) setCheckingUpdate(true);
    try {
      const res = await fetch(`${apiBase}/api/update/check`);
      if (res.ok) {
        const data = await res.json();
        setUpdateInfo(data);
      }
    } catch {
      if (!silent) {
        setUpdateInfo({
          ok: false,
          error: "Gagal terhubung ke GitHub Releases.",
        });
      }
    } finally {
      if (!silent) setCheckingUpdate(false);
    }
  };

  const applyAutoUpdate = async () => {
    if (!updateInfo?.download_url) return;
    try {
      const res = await fetch(`${apiBase}/api/update/apply`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          download_url: updateInfo.download_url,
          asset_name: updateInfo.asset_name || "",
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setUpdateProgress(data.status);
        const poll = setInterval(async () => {
          try {
            const stRes = await fetch(`${apiBase}/api/update/status`);
            if (stRes.ok) {
              const st = await stRes.json();
              setUpdateProgress(st);
              if (st.state === "error" || st.state === "idle") {
                clearInterval(poll);
              }
            }
          } catch {
            // App may be restarting during silent install
            clearInterval(poll);
          }
        }, 500);
      }
    } catch {}
  };

  useEffect(() => {
    checkForUpdates(true);
  }, []);

  useEffect(() => {
    const closeMenu = () => setCtxMenu((prev) => ({ ...prev, visible: false }));
    window.addEventListener("click", closeMenu);
    return () => window.removeEventListener("click", closeMenu);
  }, []);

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

  // Reusable adaptive theme classes for crisp Dark & Light mode
  const cardCls = isLight
    ? "bg-white border-slate-200/90 shadow-sm text-slate-900"
    : "bg-[#151821]/95 border-[#252936] shadow-lg text-zinc-100";

  const inputCls = isLight
    ? "bg-slate-50 border-slate-300 hover:border-emerald-500 text-slate-900 focus:border-emerald-600"
    : "bg-[#1c202b] border-zinc-700/90 hover:border-emerald-500/60 text-zinc-100 focus:border-emerald-500";

  const optionCls = isLight ? "bg-white text-slate-900" : "bg-zinc-900 text-zinc-100";

  const secBtnCls = isLight
    ? "bg-white hover:bg-slate-100 border-slate-300 hover:border-emerald-500 text-slate-800 shadow-xs"
    : "bg-[#181c26] hover:bg-[#222736] border-zinc-700/80 hover:border-emerald-500/60 text-zinc-100";

  const labelMutedCls = isLight ? "text-slate-700" : "text-zinc-300";
  const dividerCls = isLight ? "border-slate-200" : "border-[#252936]";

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

  const filterStudioFilesForTarget = (targetCode: string) => {
    const allowed = STUDIO_ALLOWED_EXTS[targetCode];
    if (!allowed) return;
    setStudioFiles((prev) => {
      if (prev.length === 0) return prev;
      const kept = prev.filter((f) =>
        allowed.includes(getExtDot(f.path || f.name))
      );
      const removedCount = prev.length - kept.length;
      if (removedCount > 0) {
        setStudioNotice(
          `${removedCount} file yang tidak kompatibel otomatis dibersihkan (Format diterima: ${allowed.join(", ")})`
        );
        setStudioSelectedIdx([]);
      }
      return kept;
    });
  };

  const handleStudioTargetChange = (newTarget: string) => {
    setStudioTarget(newTarget);
    setStudioNotice(null);
    filterStudioFilesForTarget(newTarget);
  };

  const navigateToStudio = (nav: NavPage, subTarget?: string) => {
    setActiveNav(nav);
    setStudioNotice(null);
    let nextTarget = subTarget;
    if (nav === "conv_video") {
      setStudioMode("video_audio");
      nextTarget = subTarget || "mp4";
    } else if (nav === "conv_image") {
      setStudioMode("image_icon");
      nextTarget = subTarget || "webp";
    } else if (nav === "conv_pdf") {
      setStudioMode("pdf_toolkit");
      nextTarget = subTarget || "merge_pdf";
    } else if (nav === "conv_office") {
      setStudioMode("office_pdf");
      nextTarget = subTarget || "pdf_to_docx";
    }
    if (nextTarget) {
      setStudioTarget(nextTarget);
      filterStudioFilesForTarget(nextTarget);
    }
  };

  const triggerNativeBrowse = async (
    mode: "files" | "folder" | "output_dir",
    forConverter: boolean = false
  ) => {
    const allowed = forConverter ? STUDIO_ALLOWED_EXTS[studioTarget] : undefined;
    const showProgress = mode !== "output_dir";
    if (showProgress) {
      setAttachProgress({
        active: true,
        label:
          mode === "folder"
            ? "Memindai folder & menambahkan file..."
            : "Memilih & menambahkan file...",
        processed: 0,
        total: 0,
        pct: 35,
      });
    }
    try {
      const res = await fetch(`${apiBase}/api/dialog/browse`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mode,
          enqueue_to_compressor: !forConverter && mode !== "output_dir",
          allowed_exts: allowed || null,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setAppState(data.state);
        if (forConverter) {
          if (data.files?.length > 0) {
            addFilesToConverterState(data.files);
          }
          if ((data.skipped_invalid || 0) > 0) {
            setStudioNotice(
              `${data.skipped_invalid} file diabaikan karena format tidak didukung. Format diterima: ${(allowed || []).join(", ")}`
            );
          }
        } else if (!forConverter && mode !== "output_dir" && data.added > 0) {
          setActiveNav("compress");
        }
      }
    } catch {
    } finally {
      if (showProgress) setAttachProgress(null);
    }
  };

  const addFilesToConverterState = (newFiles: any[]) => {
    const allowed = STUDIO_ALLOWED_EXTS[studioTarget];
    let rejected = 0;
    setStudioFiles((prev) => {
      const existing = new Set(prev.map((x) => x.path));
      const next = [...prev];
      for (const f of newFiles) {
        const extDot = getExtDot(f.path || f.name);
        if (allowed && !allowed.includes(extDot)) {
          rejected += 1;
          continue;
        }
        if (!existing.has(f.path)) {
          next.push({
            path: f.path,
            name: f.name,
            ext: f.ext || extDot.replace(".", ""),
            size_fmt: f.size_fmt || "",
            status: t("conv_status_ready"),
            output: "—",
          });
          existing.add(f.path);
        }
      }
      return next;
    });
    if (rejected > 0 && allowed) {
      setStudioNotice(
        `${rejected} file ditolak karena format tidak cocok. Format diterima: ${allowed.join(", ")}`
      );
    }
  };

  const uploadChunkWithProgress = (
    chunk: File[],
    enqueueToCompressor: boolean,
    onChunkProgress: (loadedRatio: number) => void
  ): Promise<any> =>
    new Promise((resolve, reject) => {
      const formData = new FormData();
      formData.append("enqueue_to_compressor", String(enqueueToCompressor));
      chunk.forEach((f) => formData.append("files", f));
      const xhr = new XMLHttpRequest();
      xhr.open("POST", `${apiBase}/api/upload-stage`);
      xhr.upload.onprogress = (ev) => {
        if (ev.lengthComputable && ev.total > 0) {
          onChunkProgress(ev.loaded / ev.total);
        }
      };
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            resolve(JSON.parse(xhr.responseText));
          } catch (err) {
            reject(err);
          }
        } else {
          reject(new Error(`Upload failed (${xhr.status})`));
        }
      };
      xhr.onerror = () => reject(new Error("Upload network error"));
      xhr.send(formData);
    });

  const handleDropFiles = async (
    e: React.DragEvent<HTMLDivElement>,
    forConverter: boolean = false
  ) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const droppedFiles = Array.from(e.dataTransfer.files || []);
    if (droppedFiles.length === 0) return;

    const allowed = forConverter ? STUDIO_ALLOWED_EXTS[studioTarget] : undefined;
    const validFiles = allowed
      ? droppedFiles.filter((f) => allowed.includes(getExtDot(f.name)))
      : droppedFiles;
    const rejectedCount = droppedFiles.length - validFiles.length;

    if (rejectedCount > 0 && allowed) {
      setStudioNotice(
        `${rejectedCount} file ditolak karena format tidak didukung di menu ini. Format diterima: ${allowed.join(", ")}`
      );
    } else if (forConverter) {
      setStudioNotice(null);
    }

    if (validFiles.length === 0) return;

    const CHUNK_SIZE = 10;
    const total = validFiles.length;
    setAttachProgress({
      active: true,
      label: `Menambahkan ${total} file...`,
      processed: 0,
      total,
      pct: 0,
    });

    try {
      let lastState: any = null;
      let totalAdded = 0;
      const collectedFiles: any[] = [];

      for (let start = 0; start < total; start += CHUNK_SIZE) {
        const chunk = validFiles.slice(start, start + CHUNK_SIZE);
        const data = await uploadChunkWithProgress(
          chunk,
          !forConverter,
          (ratio) => {
            const doneApprox = Math.min(
              total,
              Math.round(start + chunk.length * ratio)
            );
            const pct = Math.min(99, Math.round((doneApprox / total) * 100));
            setAttachProgress({
              active: true,
              label: `Memuat file ke antrean (${doneApprox}/${total})...`,
              processed: doneApprox,
              total,
              pct,
            });
          }
        );
        if (data?.state) lastState = data.state;
        if (data?.added) totalAdded += data.added;
        if (data?.files?.length) collectedFiles.push(...data.files);

        const doneSoFar = Math.min(total, start + chunk.length);
        setAttachProgress({
          active: true,
          label: `Memuat file ke antrean (${doneSoFar}/${total})...`,
          processed: doneSoFar,
          total,
          pct: Math.round((doneSoFar / total) * 100),
        });
      }

      if (lastState) setAppState(lastState);
      if (forConverter && collectedFiles.length > 0) {
        addFilesToConverterState(collectedFiles);
      } else if (!forConverter && totalAdded > 0) {
        setActiveNav("compress");
      }
    } catch {
    } finally {
      setAttachProgress(null);
    }
  };

  const reorderCompressQueue = async (fromIdx: number, toIdx: number) => {
    if (fromIdx === toIdx || fromIdx < 0 || toIdx < 0) return;
    const current = [...(appState?.queue || [])];
    if (fromIdx >= current.length || toIdx >= current.length) return;
    const [moved] = current.splice(fromIdx, 1);
    current.splice(toIdx, 0, moved);
    setAppState((prev: any) => (prev ? { ...prev, queue: current } : prev));
    try {
      const res = await fetch(`${apiBase}/api/queue/reorder`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ordered_ids: current.map((q) => q.id) }),
      });
      if (res.ok) {
        setAppState(await res.json());
      }
    } catch {}
  };

  const reorderStudioFiles = (fromIdx: number, toIdx: number) => {
    if (fromIdx === toIdx || fromIdx < 0 || toIdx < 0) return;
    setStudioFiles((prev) => {
      if (fromIdx >= prev.length || toIdx >= prev.length) return prev;
      const copy = [...prev];
      const [moved] = copy.splice(fromIdx, 1);
      copy.splice(toIdx, 0, moved);
      return copy;
    });
    setStudioSelectedIdx([toIdx]);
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
          merge_page_layout: studioMergeLayout,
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
    if (c === "video") return <Film className="w-4 h-4 text-purple-500 shrink-0" />;
    if (c === "photo") return <ImageIcon className="w-4 h-4 text-sky-500 shrink-0" />;
    if (c === "pdf") return <FileText className="w-4 h-4 text-rose-500 shrink-0" />;
    if (c === "office")
      return <FileSpreadsheet className="w-4 h-4 text-amber-500 shrink-0" />;
    return <Music className="w-4 h-4 text-emerald-500 shrink-0" />;
  };

  return (
    <div
      className={`h-screen w-screen flex overflow-hidden transition-colors duration-300 ${
        isLight
          ? "artcraft-ambient-light text-slate-900"
          : "artcraft-ambient-bg text-zinc-100"
      }`}
    >
      {/* ====================================================================
          1. LEFT VERTICAL SIDEBAR (ArtCraft Obsidian & Crisp Light Mode)
         ==================================================================== */}
      <aside
        className={`w-64 shrink-0 flex flex-col justify-between border-r transition-colors duration-300 ${
          isLight
            ? "bg-white/95 border-slate-200/90 shadow-xs"
            : "bg-[#111318]/95 backdrop-blur-xl border-[#232733]"
        }`}
      >
        <div className="p-4 space-y-1 overflow-y-auto">
          {/* Brand Logo (Using Uploaded 4th Image /logo.png) */}
          <div className="flex items-center justify-between px-2 py-1.5 mb-3">
            <div
              onClick={() => setActiveNav("home")}
              className="flex items-center gap-3 cursor-pointer group"
            >
              <img
                src="/logo.png"
                alt="SawIt Logo"
                className="w-11 h-11 object-contain drop-shadow-md group-hover:scale-105 transition-transform duration-200"
              />
              <span
                className={`text-xl font-extrabold font-heading tracking-tight ${
                  isLight
                    ? "bg-gradient-to-r from-slate-900 via-emerald-800 to-amber-600 bg-clip-text text-transparent"
                    : "bg-gradient-to-r from-white via-zinc-100 to-amber-400 bg-clip-text text-transparent"
                }`}
              >
                SawIt
              </span>
            </div>
            <span
              className={`text-[11px] font-bold px-2 py-0.5 rounded-md border ${
                isLight
                  ? "bg-amber-50 text-amber-700 border-amber-300"
                  : "bg-amber-500/15 text-amber-300 border-amber-500/35"
              }`}
            >
              v2.0.1-beta
            </span>
          </div>

          {/* Nav: Home */}
          <SidebarBtn
            active={activeNav === "home"}
            isLight={isLight}
            onClick={() => setActiveNav("home")}
            icon={<Home className="w-4 h-4 text-emerald-500" />}
            label={t("nav_home")}
          />

          {/* Section: COMPRESS */}
          <div
            className={`pt-3.5 pb-1 px-2.5 text-[11px] font-bold font-heading tracking-[0.14em] uppercase ${
              isLight ? "text-slate-400" : "text-zinc-500"
            }`}
          >
            {t("nav_sec_compress")}
          </div>
          <SidebarBtn
            active={activeNav === "compress"}
            isLight={isLight}
            onClick={() => setActiveNav("compress")}
            icon={<Bolt className="w-4 h-4 text-emerald-500" />}
            label={t("nav_batch_compress")}
            badge={queue.length > 0 ? String(queue.length) : undefined}
            badgeColor="emerald"
          />
          <SidebarBtn
            active={activeNav === "settings"}
            isLight={isLight}
            onClick={() => setActiveNav("settings")}
            icon={<Sliders className="w-4 h-4 text-sky-500" />}
            label={t("nav_settings")}
          />

          {/* Section: CONVERT & STUDIO */}
          <div
            className={`pt-3.5 pb-1 px-2.5 text-[11px] font-bold font-heading tracking-[0.14em] uppercase ${
              isLight ? "text-slate-400" : "text-zinc-500"
            }`}
          >
            {t("nav_sec_studio")}
          </div>
          <SidebarBtn
            active={activeNav === "conv_video"}
            isLight={isLight}
            onClick={() => navigateToStudio("conv_video")}
            icon={<Film className="w-4 h-4 text-purple-500" />}
            label={t("nav_conv_video")}
            badge="GPU"
            badgeColor="purple"
          />
          <SidebarBtn
            active={activeNav === "conv_image"}
            isLight={isLight}
            onClick={() => navigateToStudio("conv_image")}
            icon={<ImageIcon className="w-4 h-4 text-sky-500" />}
            label={t("nav_conv_image")}
            badge="ICO"
            badgeColor="sky"
          />
          <SidebarBtn
            active={activeNav === "conv_pdf"}
            isLight={isLight}
            onClick={() => navigateToStudio("conv_pdf")}
            icon={<FileText className="w-4 h-4 text-rose-500" />}
            label={t("nav_conv_pdf")}
            badge="NEW"
            badgeColor="rose"
          />
          <SidebarBtn
            active={activeNav === "conv_office"}
            isLight={isLight}
            onClick={() => navigateToStudio("conv_office")}
            icon={<FileSpreadsheet className="w-4 h-4 text-amber-500" />}
            label={t("nav_conv_office")}
            badge="DOCX"
            badgeColor="amber"
          />

          {/* Section: SYSTEM */}
          <div
            className={`pt-3.5 pb-1 px-2.5 text-[11px] font-bold font-heading tracking-[0.14em] uppercase ${
              isLight ? "text-slate-400" : "text-zinc-500"
            }`}
          >
            {t("nav_sec_system")}
          </div>
          <SidebarBtn
            active={activeNav === "logs"}
            isLight={isLight}
            onClick={() => setActiveNav("logs")}
            icon={<Terminal className="w-4 h-4 text-slate-400" />}
            label={t("nav_logs")}
          />
        </div>

        {/* Bottom Sidebar: Lifetime Saved Card + High-Contrast CTA */}
        <div
          className={`p-4 space-y-2.5 border-t ${
            isLight ? "border-slate-200 bg-slate-50/70" : "border-[#232733]"
          }`}
        >
          <div
            onClick={() => setAboutModalOpen(true)}
            className={`p-3 rounded-xl border cursor-pointer transition-all ${
              isLight
                ? "bg-emerald-50/80 border-emerald-300 hover:border-emerald-500"
                : "bg-gradient-to-br from-emerald-500/10 via-teal-500/5 to-amber-500/10 border-emerald-500/25 hover:border-emerald-400/50"
            }`}
          >
            <div
              className={`flex items-center gap-2 text-xs font-bold ${
                isLight ? "text-emerald-800" : "text-emerald-400"
              }`}
            >
              <Award className="w-4 h-4 text-amber-500 shrink-0" />
              <span className="truncate">
                {lifeStats.lifetime_saved_fmt || "0 B"} ({lifeStats.total_files_compressed || 0})
              </span>
            </div>
            {batchState.session_saved_pct > 0 && (
              <div
                className={`mt-1 text-xs font-semibold truncate ${
                  isLight ? "text-amber-700" : "text-amber-300/90"
                }`}
              >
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
            className={`w-full py-2.5 px-3.5 rounded-lg font-heading font-bold text-xs tracking-wider uppercase flex items-center justify-center gap-2 shadow-md transition-all duration-200 hover:scale-[1.01] ${
              isLight
                ? "bg-slate-900 text-white hover:bg-emerald-600"
                : "bg-white text-zinc-950 hover:bg-gradient-to-r hover:from-emerald-400 hover:to-teal-300"
            }`}
          >
            <Coffee className="w-4 h-4 stroke-[2.5] shrink-0" />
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
          className={`h-16 shrink-0 px-6 flex items-center justify-between border-b transition-colors ${
            isLight
              ? "bg-white/90 backdrop-blur-md border-slate-200"
              : "bg-[#0e1015]/85 backdrop-blur-md border-[#232733]"
          }`}
        >
          <div className="flex items-center gap-3.5 min-w-0">
            <span
              className={`px-3 py-1 rounded-md text-xs font-heading font-bold tracking-widest uppercase border ${
                isLight
                  ? "bg-slate-900 text-white border-slate-800"
                  : "bg-zinc-800/90 text-zinc-100 border-zinc-700/80"
              }`}
            >
              {activeNav.toUpperCase().replace("_", " ")}
            </span>
            <p
              className={`text-sm font-medium truncate hidden md:block ${
                isLight ? "text-slate-600" : "text-zinc-400"
              }`}
            >
              {t("app_tagline")}
            </p>
          </div>

          <div className="flex items-center gap-2.5">
            {/* GPU Hardware Acceleration Pill */}
            <div
              className={`hidden sm:flex items-center gap-2 px-3.5 py-1.5 rounded-lg border text-xs font-bold ${
                isLight
                  ? "bg-emerald-50 border-emerald-300 text-emerald-800"
                  : "bg-gradient-to-r from-emerald-500/15 to-teal-500/10 border-emerald-500/35 text-emerald-300"
              }`}
            >
              <HardDrive className="w-4 h-4 text-emerald-500 shrink-0" />
              <span className="truncate max-w-[270px]">{hwBadge}</span>
            </div>

            {/* About & Check Update Button */}
            <button
              onClick={() => setAboutModalOpen(true)}
              className={`px-3.5 py-1.5 rounded-lg border text-xs font-bold flex items-center gap-1.5 transition-all cursor-pointer ${
                isLight
                  ? "bg-amber-50 hover:bg-amber-100 border-amber-300 text-amber-800"
                  : "bg-amber-500/10 hover:bg-amber-500/20 border-amber-500/30 text-amber-300"
              }`}
            >
              <Gem className="w-4 h-4 text-amber-500" />
              <span>{t("btn_about_support")}</span>
              {updateInfo?.update_available && (
                <span className="ml-1 px-1.5 py-0.5 rounded bg-emerald-500 text-zinc-950 text-[10px] font-extrabold animate-pulse">
                  UPDATE
                </span>
              )}
            </button>

            {/* Theme Toggle */}
            <button
              onClick={() =>
                updateSetting({ theme: isLight ? "dark" : "light" })
              }
              className={`p-2 rounded-lg border transition-all cursor-pointer ${
                isLight
                  ? "bg-slate-100 hover:bg-slate-200 border-slate-300 text-slate-800"
                  : "bg-zinc-800/80 hover:bg-zinc-700 border-zinc-700 text-zinc-200"
              }`}
              title={t("btn_theme_toggle")}
            >
              {isLight ? (
                <Moon className="w-4 h-4 text-slate-700" />
              ) : (
                <Sun className="w-4 h-4 text-amber-400" />
              )}
            </button>

            {/* 6-Language Live Switcher */}
            <div className="relative flex items-center">
              <Globe className="w-4 h-4 text-emerald-500 absolute left-3 pointer-events-none" />
              <select
                value={appState?.language || "id"}
                onChange={(e) => updateSetting({}, undefined, e.target.value)}
                className={`pl-9 pr-7 py-1.5 rounded-lg border text-xs font-bold focus:outline-none transition-colors cursor-pointer ${
                  isLight
                    ? "bg-white hover:border-emerald-500 border-slate-300 text-slate-800"
                    : "bg-zinc-900/90 hover:border-emerald-500/60 border-zinc-700/90 text-zinc-200"
                }`}
              >
                {Object.entries(
                  appState?.supported_languages || {
                    id: "[ID] Bahasa Indonesia",
                    en: "[US] English (US)",
                  }
                ).map(([code, label]) => (
                  <option key={code} value={code} className={optionCls}>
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
          {/* Global File Attach / Upload Progress Banner */}
          {attachProgress?.active && (
            <div
              className={`mb-4 p-3.5 rounded-xl border flex flex-col gap-2 shadow-sm ${
                isLight
                  ? "bg-emerald-50 border-emerald-300 text-emerald-900"
                  : "bg-emerald-500/10 border-emerald-500/35 text-emerald-200"
              }`}
            >
              <div className="flex items-center justify-between text-xs font-bold">
                <span className="flex items-center gap-2">
                  <Loader2 className="w-4 h-4 animate-spin text-emerald-500 shrink-0" />
                  <span>{attachProgress.label}</span>
                </span>
                <span>{attachProgress.pct}%</span>
              </div>
              <div
                className={`h-2 w-full rounded-full overflow-hidden ${
                  isLight ? "bg-emerald-200/80" : "bg-zinc-800"
                }`}
              >
                <div
                  className="h-full bg-gradient-to-r from-emerald-500 to-teal-400 transition-all duration-200"
                  style={{ width: `${attachProgress.pct}%` }}
                />
              </div>
            </div>
          )}

          {/* Global Menu Validation / Incompatible File Notice */}
          {studioNotice && (
            <div
              className={`mb-4 px-4 py-2.5 rounded-xl border flex items-center justify-between gap-3 text-xs font-semibold ${
                isLight
                  ? "bg-amber-50 border-amber-300 text-amber-900"
                  : "bg-amber-500/15 border-amber-500/35 text-amber-200"
              }`}
            >
              <div className="flex items-center gap-2">
                <TriangleAlert className="w-4 h-4 text-amber-500 shrink-0" />
                <span>{studioNotice}</span>
              </div>
              <button
                onClick={() => setStudioNotice(null)}
                className="p-1 rounded hover:bg-black/10 cursor-pointer shrink-0"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </div>
          )}
          {/* ----------------------------------------------------------------
              PAGE 0: ARTCRAFT BENTO HOME DASHBOARD
             ---------------------------------------------------------------- */}
          {activeNav === "home" && (
            <div className="max-w-6xl mx-auto space-y-6 animate-fadeIn">
              {/* Hero Header */}
              <div className="space-y-2.5 pt-2">
                <h1 className="text-3xl sm:text-4xl font-extrabold font-heading tracking-tight">
                  <span
                    className={
                      isLight
                        ? "bg-gradient-to-r from-slate-900 via-slate-800 to-emerald-600 bg-clip-text text-transparent"
                        : "bg-gradient-to-r from-white via-zinc-100 to-emerald-400 bg-clip-text text-transparent"
                    }
                  >
                    {t("hero_title")}
                  </span>
                </h1>
                <p
                  className={`text-base max-w-3xl ${
                    isLight ? "text-slate-600" : "text-zinc-400"
                  }`}
                >
                  {t("hero_subtitle")}
                </p>
              </div>

              {/* Section Divider */}
              <div
                className={`pt-2 border-b pb-2.5 flex items-center justify-between ${dividerCls}`}
              >
                <span
                  className={`text-xs font-heading font-bold tracking-[0.16em] uppercase ${
                    isLight ? "text-slate-500" : "text-zinc-400"
                  }`}
                >
                  COMPRESS &amp; CONVERT STUDIO
                </span>
                <span
                  className={`text-xs font-semibold flex items-center gap-1.5 ${
                    isLight ? "text-emerald-700" : "text-emerald-400"
                  }`}
                >
                  <ShieldCheck className="w-4 h-4" /> 100% Local &amp; Offline Engine
                </span>
              </div>

              {/* 3x2 ArtCraft Bento Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <BentoCard
                  title={t("card_compress_title")}
                  desc={t("card_compress_desc")}
                  badge="CORE"
                  accent="emerald"
                  isLight={isLight}
                  icon={<Bolt className="w-5 h-5 text-emerald-500" />}
                  onClick={() => setActiveNav("compress")}
                />
                <BentoCard
                  title={t("card_video_title")}
                  desc={t("card_video_desc")}
                  badge="GPU"
                  accent="purple"
                  isLight={isLight}
                  icon={<Film className="w-5 h-5 text-purple-500" />}
                  onClick={() => navigateToStudio("conv_video", "mp4")}
                />
                <BentoCard
                  title={t("card_image_title")}
                  desc={t("card_image_desc")}
                  badge="ICO"
                  accent="sky"
                  isLight={isLight}
                  icon={<ImageIcon className="w-5 h-5 text-sky-500" />}
                  onClick={() => navigateToStudio("conv_image", "webp")}
                />
                <BentoCard
                  title={t("card_pdf_merge_title")}
                  desc={t("card_pdf_merge_desc")}
                  badge="STUDIO"
                  accent="rose"
                  isLight={isLight}
                  icon={<FileText className="w-5 h-5 text-rose-500" />}
                  onClick={() => navigateToStudio("conv_pdf", "merge_pdf")}
                />
                <BentoCard
                  title={t("card_pdf_img_title")}
                  desc={t("card_pdf_img_desc")}
                  badge="NEW"
                  accent="teal"
                  isLight={isLight}
                  icon={<Layers className="w-5 h-5 text-teal-500" />}
                  onClick={() => navigateToStudio("conv_pdf", "images_to_single_pdf")}
                />
                <BentoCard
                  title={t("card_office_title")}
                  desc={t("card_office_desc")}
                  badge="DOCX"
                  accent="amber"
                  isLight={isLight}
                  icon={<FileSpreadsheet className="w-5 h-5 text-amber-500" />}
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
              {/* Top Control Card (Symmetric Stacked-Label Grid) */}
              <div className={`p-4 rounded-xl border space-y-3.5 ${cardCls}`}>
                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3.5 items-end">
                  <div className="flex flex-col gap-1.5">
                    <span className={`text-xs font-semibold tracking-wide ${labelMutedCls}`}>
                      {t("lbl_profile")}
                    </span>
                    <select
                      value={settings.active_profile || "default_public"}
                      onChange={(e) => updateSetting({}, e.target.value)}
                      className={`w-full h-10 px-3 rounded-lg border text-sm font-medium focus:outline-none ${inputCls}`}
                    >
                      <option value="default_public" className={optionCls}>{t("profile_default_public")}</option>
                      <option value="high_quality" className={optionCls}>{t("profile_high_quality")}</option>
                      <option value="balanced" className={optionCls}>{t("profile_balanced")}</option>
                      <option value="extreme" className={optionCls}>{t("profile_extreme")}</option>
                      <option value="production" className={optionCls}>{t("profile_production")}</option>
                    </select>
                  </div>

                  <div className="flex flex-col gap-1.5">
                    <span className={`text-xs font-semibold tracking-wide ${labelMutedCls}`}>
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
                      className={`w-full h-10 px-3 rounded-lg border text-sm font-semibold focus:outline-none transition-colors ${
                        settings.output_mode === "overwrite"
                          ? "bg-rose-500/15 border-rose-500 text-rose-600 dark:text-rose-300"
                          : inputCls
                      }`}
                    >
                      <option value="safe_copy" className={optionCls}>{t("mode_safe_copy")}</option>
                      <option value="custom_folder" className={optionCls}>{t("mode_custom_folder")}</option>
                      <option value="overwrite" className={optionCls}>{t("mode_overwrite")}</option>
                    </select>
                  </div>

                  {settings.output_mode === "custom_folder" && (
                    <div className="flex flex-col gap-1.5 md:col-span-2 xl:col-span-1">
                      <span className={`text-xs font-semibold tracking-wide ${labelMutedCls}`}>
                        {t("placeholder_out_dir")}
                      </span>
                      <div className="flex items-center gap-2">
                        <input
                          type="text"
                          readOnly
                          value={settings.custom_output_dir || ""}
                          placeholder={t("placeholder_out_dir")}
                          className={`flex-1 min-w-0 h-10 px-3 rounded-lg border text-sm ${inputCls}`}
                        />
                        <button
                          onClick={() => triggerNativeBrowse("output_dir")}
                          className="h-10 px-3 rounded-lg bg-sky-500/15 hover:bg-sky-500/25 border border-sky-500/40 text-sky-600 dark:text-sky-300 text-sm font-semibold flex items-center gap-1.5 whitespace-nowrap shrink-0 cursor-pointer"
                        >
                          <FolderPlus className="w-4 h-4 shrink-0" />
                          <span>{t("btn_browse_out")}</span>
                        </button>
                        {settings.custom_output_dir && (
                          <button
                            onClick={() =>
                              openInExplorer(settings.custom_output_dir, false)
                            }
                            className="h-10 px-3 rounded-lg bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-500/40 text-emerald-600 dark:text-emerald-300 text-sm font-semibold flex items-center gap-1.5 whitespace-nowrap shrink-0 cursor-pointer"
                          >
                            <ExternalLink className="w-4 h-4 shrink-0" />
                            <span>{t("btn_open_out")}</span>
                          </button>
                        )}
                      </div>
                    </div>
                  )}

                  <div
                    className={`flex flex-col gap-1.5 ${
                      settings.output_mode !== "custom_folder" ? "xl:col-span-2" : ""
                    }`}
                  >
                    <span className={`text-xs font-semibold tracking-wide opacity-0 select-none hidden md:block`}>
                      Opsi
                    </span>
                    <label
                      className={`h-10 px-3 rounded-lg border flex items-center gap-2.5 text-sm font-medium cursor-pointer whitespace-nowrap ${inputCls}`}
                    >
                      <input
                        type="checkbox"
                        checked={settings.skip_already_compressed ?? true}
                        onChange={(e) =>
                          updateSetting({ skip_already_compressed: e.target.checked })
                        }
                        className="w-4 h-4 rounded accent-emerald-500 cursor-pointer shrink-0"
                      />
                      <span className="truncate">{t("chk_skip_compressed")}</span>
                    </label>
                  </div>
                </div>

                <div className={`border-t ${dividerCls}`} />

                {/* Row 2: Active Category Filters | Min Size Filter */}
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex flex-wrap items-center gap-4">
                    <span className={`text-sm font-semibold ${labelMutedCls}`}>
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
                        className="flex items-center gap-2 text-sm font-medium cursor-pointer hover:text-emerald-500 transition-colors"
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
                    <span className={`text-sm font-semibold ${labelMutedCls}`}>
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
                      className={`w-24 px-3 py-1 rounded-lg border text-sm font-semibold focus:outline-none ${inputCls}`}
                    />
                  </div>
                </div>
              </div>

              {/* Action Toolbar */}
              <div className="flex flex-wrap items-center justify-between gap-2.5">
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    onClick={() => triggerNativeBrowse("files", false)}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-2 whitespace-nowrap shrink-0 transition-all cursor-pointer ${secBtnCls}`}
                  >
                    <FilePlus2 className="w-4 h-4 text-emerald-500 shrink-0" />
                    <span>{t("btn_add_files")}</span>
                  </button>
                  <button
                    onClick={() => triggerNativeBrowse("folder", false)}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-2 whitespace-nowrap shrink-0 transition-all cursor-pointer ${secBtnCls}`}
                  >
                    <FolderPlus className="w-4 h-4 text-amber-500 shrink-0" />
                    <span>{t("btn_add_folder")}</span>
                  </button>
                  <button
                    disabled={selectedIds.length === 0}
                    onClick={() =>
                      performQueueAction("remove_selected", selectedIds)
                    }
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-2 whitespace-nowrap shrink-0 transition-all disabled:opacity-40 cursor-pointer ${secBtnCls}`}
                  >
                    <UserMinus className="w-4 h-4 text-rose-500 shrink-0" />
                    <span>{t("btn_remove_selected")}</span>
                  </button>
                  <button
                    disabled={queue.length === 0}
                    onClick={() => performQueueAction("clear_all")}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-2 whitespace-nowrap shrink-0 transition-all disabled:opacity-40 cursor-pointer ${secBtnCls}`}
                  >
                    <Trash2 className="w-4 h-4 text-rose-500 shrink-0" />
                    <span>{t("btn_clear_queue")}</span>
                  </button>

                  {queue.length > 0 && (
                    <span className="pl-2 text-sm font-bold text-emerald-500 whitespace-nowrap">
                      {t("lbl_selected_count", {
                        selected: selectedIds.length,
                        total: queue.length,
                      })}
                    </span>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-2 shrink-0">
                  <button
                    disabled={batchState.is_running || queue.length === 0}
                    onClick={() => requestStartBatch(null)}
                    className="px-5 py-2 rounded-lg bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 disabled:opacity-40 text-zinc-950 font-heading font-extrabold text-sm tracking-wide flex items-center gap-2 whitespace-nowrap shrink-0 shadow-lg shadow-emerald-500/20 transition-all hover:scale-[1.01] cursor-pointer"
                  >
                    <Bolt className="w-4 h-4 fill-zinc-950 shrink-0" />
                    <span>{t("btn_start")}</span>
                  </button>
                  <button
                    disabled={!batchState.is_running}
                    onClick={() =>
                      controlBatch(batchState.is_paused ? "resume" : "pause")
                    }
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-1.5 whitespace-nowrap shrink-0 disabled:opacity-40 ${secBtnCls}`}
                  >
                    {batchState.is_paused ? (
                      <>
                        <Play className="w-4 h-4 text-emerald-500 shrink-0" />
                        <span>{t("btn_resume")}</span>
                      </>
                    ) : (
                      <>
                        <Pause className="w-4 h-4 text-amber-500 shrink-0" />
                        <span>{t("btn_pause")}</span>
                      </>
                    )}
                  </button>
                  <button
                    disabled={!batchState.is_running}
                    onClick={() => controlBatch("cancel")}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-1.5 whitespace-nowrap shrink-0 disabled:opacity-40 ${secBtnCls}`}
                  >
                    <Square className="w-4 h-4 text-rose-500 shrink-0" />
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
                      ? "border-amber-500 bg-amber-500/10 scale-[0.995]"
                      : isLight
                      ? "border-emerald-500/50 hover:border-emerald-600 bg-white/80 hover:bg-emerald-50/50 shadow-xs"
                      : "border-emerald-500/40 hover:border-emerald-400 bg-gradient-to-b from-[#151923]/80 to-[#11141c]/80 hover:bg-emerald-500/[0.04]"
                  }`}
                >
                  <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-emerald-500/20 to-teal-500/10 border border-emerald-500/30 flex items-center justify-center mb-4 shadow-xl shadow-emerald-500/10">
                    <CloudUpload className="w-8 h-8 text-emerald-500" />
                  </div>
                  <h3
                    className={`text-xl font-bold font-heading mb-1.5 ${
                      isLight ? "text-emerald-700" : "text-emerald-300"
                    }`}
                  >
                    {t("drop_title")}
                  </h3>
                  <p
                    className={`text-sm max-w-lg mb-2 ${
                      isLight ? "text-slate-600" : "text-zinc-400"
                    }`}
                  >
                    {t("drop_subtitle")}
                  </p>
                  <p
                    className={`text-xs max-w-md ${
                      isLight ? "text-slate-500" : "text-zinc-500"
                    }`}
                  >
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
                    className={`py-2.5 px-4 rounded-xl border border-dashed flex items-center justify-center gap-2.5 cursor-pointer transition-all ${
                      isLight
                        ? "border-emerald-500/60 bg-emerald-50/70 hover:bg-emerald-100/70 text-emerald-800"
                        : "border-emerald-500/40 hover:border-emerald-400 bg-emerald-500/[0.04] hover:bg-emerald-500/[0.09] text-emerald-300"
                    }`}
                  >
                    <CloudUpload className="w-4 h-4 text-emerald-500" />
                    <span className="text-sm font-bold">{t("drop_title")}</span>
                  </div>

                  {/* Queue Table with Drag Handle, Header Checkbox & Per-Row Checkboxes */}
                  <div
                    onDragOver={(e) => e.preventDefault()}
                    onDrop={(e) => {
                      if (dragRow?.scope === "compress") return;
                      if (e.dataTransfer.files?.length > 0) {
                        handleDropFiles(e, false);
                      }
                    }}
                    className={`flex-1 overflow-auto rounded-xl border ${
                      isLight
                        ? "bg-white border-slate-200 shadow-xs"
                        : "bg-[#141720]/90 border-[#252936]"
                    }`}
                  >
                    <table className="w-full text-left border-collapse text-sm">
                      <thead
                        className={`sticky top-0 z-10 border-b uppercase text-xs font-heading font-bold tracking-wider ${
                          isLight
                            ? "bg-slate-100 border-slate-200 text-slate-700"
                            : "bg-[#191d28] border-[#282d3e] text-zinc-300"
                        }`}
                      >
                        <tr>
                          <th className="py-3 px-2 w-8 text-center" title="Seret untuk ubah urutan">
                            <GripVertical className="w-3.5 h-3.5 mx-auto opacity-40" />
                          </th>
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
                      <tbody
                        className={`divide-y ${
                          isLight ? "divide-slate-100" : "divide-[#1f2330]"
                        }`}
                      >
                        {queue.map((item, qIdx) => {
                          const isSel = selectedIds.includes(item.id);
                          const isDropTarget =
                            dragRow?.scope === "compress" && dragOverIdx === qIdx;
                          return (
                            <tr
                              key={item.id}
                              draggable={!batchState.is_running}
                              onDragStart={(e) => {
                                setDragRow({ scope: "compress", index: qIdx });
                                e.dataTransfer.effectAllowed = "move";
                              }}
                              onDragOver={(e) => {
                                if (dragRow?.scope === "compress") {
                                  e.preventDefault();
                                  setDragOverIdx(qIdx);
                                }
                              }}
                              onDrop={(e) => {
                                if (dragRow?.scope === "compress") {
                                  e.preventDefault();
                                  e.stopPropagation();
                                  const from = dragRow.index;
                                  setDragRow(null);
                                  setDragOverIdx(null);
                                  reorderCompressQueue(from, qIdx);
                                }
                              }}
                              onDragEnd={() => {
                                setDragRow(null);
                                setDragOverIdx(null);
                              }}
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
                                isDropTarget ? "border-t-2 border-emerald-500" : ""
                              } ${
                                isSel
                                  ? isLight
                                    ? "bg-emerald-500/15 hover:bg-emerald-500/20 font-semibold"
                                    : "bg-emerald-500/20 hover:bg-emerald-500/25 font-medium"
                                  : isLight
                                  ? "hover:bg-slate-50"
                                  : "hover:bg-white/[0.04]"
                              }`}
                            >
                              <td
                                className="py-2.5 px-2 text-center cursor-grab active:cursor-grabbing text-slate-400 hover:text-emerald-500"
                                onClick={(e) => e.stopPropagation()}
                                title="Seret untuk ubah urutan"
                              >
                                <GripVertical className="w-4 h-4 mx-auto" />
                              </td>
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
                              <td className="py-2.5 px-3 flex items-center gap-2.5 font-medium">
                                {renderCatIcon(item.category)}
                                <span className="truncate max-w-md">
                                  {item.file_name}
                                </span>
                              </td>
                              <td
                                className={`py-2.5 px-3 uppercase font-semibold text-xs ${
                                  isLight ? "text-slate-500" : "text-zinc-400"
                                }`}
                              >
                                {item.category}
                              </td>
                              <td className="py-2.5 px-3">{item.orig_size_fmt}</td>
                              <td className="py-2.5 px-3">{item.new_size_fmt}</td>
                              <td className="py-2.5 px-3 font-bold text-emerald-600 dark:text-emerald-400">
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
              <div
                className={`h-8 rounded-xl border overflow-hidden relative flex items-center justify-center shadow-inner ${
                  isLight
                    ? "bg-slate-200 border-slate-300"
                    : "bg-[#161922] border-[#262b38]"
                }`}
              >
                <div
                  className="absolute left-0 top-0 bottom-0 progress-gradient-animated transition-all duration-300"
                  style={{ width: `${batchState.progress_pct || 0}%` }}
                />
                <span
                  className={`relative z-10 text-xs font-heading font-extrabold tracking-wider ${
                    isLight && (batchState.progress_pct || 0) < 48
                      ? "text-slate-800"
                      : "text-white drop-shadow"
                  }`}
                >
                  {(() => {
                    const pct = batchState.progress_pct || 0;
                    if (!batchState.is_running) return `${pct}%`;
                    const isIndo =
                      appState?.language === "id" || appState?.language === "ms";
                    const eta = batchState.eta_seconds;
                    if (typeof eta === "number" && eta > 0) {
                      const h = Math.floor(eta / 3600);
                      const m = Math.floor((eta % 3600) / 60);
                      const s = eta % 60;
                      const etaFmt =
                        h > 0
                          ? `${h}${isIndo ? "j" : "h"} ${m}m`
                          : m > 0
                          ? `${m}m ${s}${isIndo ? "d" : "s"}`
                          : `${s}${isIndo ? " dtk" : "s"}`;
                      return `${pct}%  •  ${
                        isIndo ? "Estimasi sisa" : "ETA"
                      } ~${etaFmt}`;
                    }
                    return `${pct}%  •  ${
                      isIndo ? "Menghitung estimasi..." : "Estimating..."
                    }`;
                  })()}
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
              {/* Top Converter Config Bar (Symmetric Stacked-Label Grid) */}
              <div className={`p-4 rounded-xl border ${cardCls}`}>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5 items-end">
                  <div className="flex flex-col gap-1.5">
                    <span className={`text-xs font-semibold tracking-wide ${labelMutedCls}`}>
                      {t("conv_lbl_target")}
                    </span>
                    <select
                      value={studioTarget}
                      onChange={(e) => handleStudioTargetChange(e.target.value)}
                      className={`w-full h-10 px-3 rounded-lg border text-sm font-bold focus:outline-none ${
                        isLight
                          ? "bg-emerald-50 border-emerald-400 text-emerald-900"
                          : "bg-[#1c202b] border-emerald-500/40 text-emerald-300"
                      }`}
                    >
                      {(STUDIO_TARGETS[studioMode] || []).map((opt) => (
                        <option key={opt.code} value={opt.code} className={optionCls}>
                          {opt.label}
                        </option>
                      ))}
                    </select>
                  </div>

                  {(studioMode === "pdf_toolkit" || studioMode === "office_pdf") &&
                    ["pdf_to_jpg", "pdf_to_png", "split_extract", "pdf_to_docx"].includes(
                      studioTarget
                    ) && (
                      <div className="flex flex-col gap-1.5">
                        <span className={`text-xs font-semibold tracking-wide ${labelMutedCls}`}>
                          {t("conv_lbl_pages")}
                        </span>
                        <input
                          type="text"
                          value={studioPages}
                          onChange={(e) => setStudioPages(e.target.value)}
                          placeholder="all, 1-3, 5"
                          className={`w-full h-10 px-3 rounded-lg border text-sm ${inputCls}`}
                        />
                      </div>
                    )}

                  {(studioMode === "pdf_toolkit" || studioMode === "office_pdf") &&
                    [
                      "images_to_single_pdf",
                      "images_to_separate_pdfs",
                      "pdf_to_jpg",
                      "pdf_to_png",
                    ].includes(studioTarget) && (
                      <div className="flex flex-col gap-1.5">
                        <span className={`text-xs font-semibold tracking-wide ${labelMutedCls}`}>
                          {t("conv_lbl_dpi")}
                        </span>
                        <select
                          value={studioDpiLayout}
                          onChange={(e) => setStudioDpiLayout(e.target.value)}
                          className={`w-full h-10 px-3 rounded-lg border text-sm ${inputCls}`}
                        >
                          <option value="fit_150" className={optionCls}>Fit to Image Size / 150 DPI</option>
                          <option value="a4_p_300" className={optionCls}>A4 Portrait / 300 DPI (High)</option>
                          <option value="a4_l" className={optionCls}>A4 Landscape</option>
                        </select>
                      </div>
                    )}

                  {studioMode === "pdf_toolkit" && studioTarget === "merge_pdf" && (
                    <div className="flex flex-col gap-1.5">
                      <span className={`text-xs font-semibold tracking-wide ${labelMutedCls}`}>
                        Ukuran Halaman
                      </span>
                      <select
                        value={studioMergeLayout}
                        onChange={(e) => setStudioMergeLayout(e.target.value)}
                        className={`w-full h-10 px-3 rounded-lg border text-sm ${inputCls}`}
                      >
                        <option value="fit_width" className={optionCls}>
                          Samakan Lebar A4 (Rapi & Seragam)
                        </option>
                        <option value="a4_portrait" className={optionCls}>
                          A4 Portrait Penuh (595 × 842 pt)
                        </option>
                        <option value="original" className={optionCls}>
                          Ukuran Asli Tiap File (Original)
                        </option>
                      </select>
                    </div>
                  )}

                  {studioMode === "pdf_toolkit" &&
                    ["merge_pdf", "images_to_single_pdf"].includes(studioTarget) && (
                      <div className="flex flex-col gap-1.5">
                        <span className={`text-xs font-semibold tracking-wide ${labelMutedCls}`}>
                          {t("conv_out_filename")}
                        </span>
                        <input
                          type="text"
                          value={studioMergedName}
                          onChange={(e) => setStudioMergedName(e.target.value)}
                          className={`w-full h-10 px-3 rounded-lg border text-sm ${inputCls}`}
                        />
                      </div>
                    )}

                  <div className="flex flex-col gap-1.5">
                    <span className="text-xs font-semibold tracking-wide opacity-0 select-none hidden md:block">
                      Opsi
                    </span>
                    <label
                      className={`w-full h-10 px-3 rounded-lg border flex items-center gap-2.5 text-sm font-medium cursor-pointer whitespace-nowrap ${inputCls}`}
                    >
                      <input
                        type="checkbox"
                        checked={studioAlsoCompress}
                        onChange={(e) => setStudioAlsoCompress(e.target.checked)}
                        className="w-4 h-4 rounded accent-emerald-500 shrink-0"
                      />
                      <span className="truncate">{t("conv_chk_also_compress")}</span>
                    </label>
                  </div>
                </div>
              </div>

              {/* Converter Toolbar */}
              <div className="flex flex-wrap items-center justify-between gap-2.5">
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    onClick={() => triggerNativeBrowse("files", true)}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-2 whitespace-nowrap shrink-0 cursor-pointer ${secBtnCls}`}
                  >
                    <FilePlus2 className="w-4 h-4 text-emerald-500 shrink-0" />
                    <span>{t("btn_add_files")}</span>
                  </button>
                  <button
                    onClick={() => triggerNativeBrowse("folder", true)}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-2 whitespace-nowrap shrink-0 cursor-pointer ${secBtnCls}`}
                  >
                    <FolderPlus className="w-4 h-4 text-amber-500 shrink-0" />
                    <span>{t("btn_add_folder")}</span>
                  </button>
                  <button
                    onClick={() => moveConverterItem(-1)}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-1.5 whitespace-nowrap shrink-0 cursor-pointer ${secBtnCls}`}
                  >
                    <ArrowUp className="w-4 h-4 text-sky-500 shrink-0" />
                    <span>{t("conv_btn_up")}</span>
                  </button>
                  <button
                    onClick={() => moveConverterItem(1)}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-1.5 whitespace-nowrap shrink-0 cursor-pointer ${secBtnCls}`}
                  >
                    <ArrowDown className="w-4 h-4 text-sky-500 shrink-0" />
                    <span>{t("conv_btn_down")}</span>
                  </button>
                  <button
                    disabled={studioSelectedIdx.length === 0}
                    onClick={() => {
                      setStudioFiles((prev) =>
                        prev.filter((_, i) => !studioSelectedIdx.includes(i))
                      );
                      setStudioSelectedIdx([]);
                    }}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-1.5 whitespace-nowrap shrink-0 disabled:opacity-40 cursor-pointer ${secBtnCls}`}
                  >
                    <UserMinus className="w-4 h-4 text-rose-500 shrink-0" />
                    <span>{t("btn_remove_selected")}</span>
                  </button>
                  <button
                    disabled={studioFiles.length === 0}
                    onClick={() => {
                      setStudioFiles([]);
                      setStudioSelectedIdx([]);
                    }}
                    className={`px-3.5 py-2 rounded-lg border text-sm font-semibold flex items-center gap-1.5 whitespace-nowrap shrink-0 disabled:opacity-40 cursor-pointer ${secBtnCls}`}
                  >
                    <Trash2 className="w-4 h-4 text-rose-500 shrink-0" />
                    <span>{t("btn_clear_queue")}</span>
                  </button>
                </div>

                <button
                  disabled={studioRunning || studioFiles.length === 0}
                  onClick={runConverterBatch}
                  className="px-5 py-2 rounded-lg bg-gradient-to-r from-purple-600 via-indigo-600 to-emerald-500 hover:opacity-95 disabled:opacity-40 text-white font-heading font-extrabold text-sm tracking-wide flex items-center gap-2 whitespace-nowrap shrink-0 shadow-lg shadow-purple-500/20 transition-all cursor-pointer"
                >
                  {studioRunning ? (
                    <Loader2 className="w-4 h-4 animate-spin shrink-0" />
                  ) : (
                    <Wand2 className="w-4 h-4 shrink-0" />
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
                  className={`flex-1 min-h-[260px] rounded-2xl border-2 border-dashed flex flex-col items-center justify-center p-8 text-center cursor-pointer transition-all ${
                    isLight
                      ? "border-purple-400/60 hover:border-emerald-500 bg-white/80 hover:bg-purple-50/40 shadow-xs"
                      : "border-purple-500/40 hover:border-emerald-400 bg-gradient-to-b from-[#151824]/80 to-[#11131c]/80"
                  }`}
                >
                  <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-purple-500/20 to-emerald-500/10 border border-purple-500/30 flex items-center justify-center mb-4">
                    <RefreshCw className="w-8 h-8 text-purple-500" />
                  </div>
                  <h3 className="text-xl font-bold font-heading mb-1.5">
                    {t("drop_title")}
                  </h3>
                  <p className={`text-sm max-w-lg mb-2 ${isLight ? "text-slate-600" : "text-zinc-400"}`}>
                    {t("drop_subtitle")}
                  </p>
                  <p className={`text-xs font-semibold max-w-xl ${isLight ? "text-purple-700" : "text-purple-300"}`}>
                    Format didukung: {(STUDIO_ALLOWED_EXTS[studioTarget] || []).join(", ")}
                  </p>
                </div>
              ) : (
                <div className="flex-1 flex flex-col gap-2.5 min-h-0">
                  {/* Compact Drop Banner above Converter Table */}
                  <div
                    onDragOver={(e) => {
                      e.preventDefault();
                      setIsDragging(true);
                    }}
                    onDragLeave={() => setIsDragging(false)}
                    onDrop={(e) => handleDropFiles(e, true)}
                    onClick={() => triggerNativeBrowse("files", true)}
                    className={`py-2 px-4 rounded-xl border border-dashed flex items-center justify-center gap-2.5 cursor-pointer transition-all ${
                      isLight
                        ? "border-purple-400/70 bg-purple-50/60 hover:bg-purple-100/70 text-purple-900"
                        : "border-purple-500/40 hover:border-emerald-400 bg-purple-500/[0.06] hover:bg-purple-500/[0.12] text-purple-200"
                    }`}
                  >
                    <CloudUpload className="w-4 h-4 text-purple-500 shrink-0" />
                    <span className="text-xs sm:text-sm font-bold">
                      {t("drop_title")} ({(STUDIO_ALLOWED_EXTS[studioTarget] || []).join(", ")})
                    </span>
                  </div>

                  <div
                    onDragOver={(e) => e.preventDefault()}
                    onDrop={(e) => {
                      if (dragRow?.scope === "studio") return;
                      if (e.dataTransfer.files?.length > 0) {
                        handleDropFiles(e, true);
                      }
                    }}
                    className={`flex-1 overflow-auto rounded-xl border ${
                      isLight
                        ? "bg-white border-slate-200 shadow-xs"
                        : "bg-[#141720]/90 border-[#252936]"
                    }`}
                  >
                    <table className="w-full text-left border-collapse text-sm">
                      <thead
                        className={`sticky top-0 z-10 border-b uppercase text-xs font-heading font-bold ${
                          isLight
                            ? "bg-slate-100 border-slate-200 text-slate-700"
                            : "bg-[#191d28] border-[#282d3e] text-zinc-300"
                        }`}
                      >
                        <tr>
                          <th className="py-3 px-2 w-8 text-center" title="Seret untuk ubah urutan">
                            <GripVertical className="w-3.5 h-3.5 mx-auto opacity-40" />
                          </th>
                          <th className="py-3 px-3 w-10 text-center">
                            <input
                              type="checkbox"
                              checked={
                                studioFiles.length > 0 &&
                                studioSelectedIdx.length === studioFiles.length
                              }
                              onChange={() => {
                                if (studioSelectedIdx.length === studioFiles.length) {
                                  setStudioSelectedIdx([]);
                                } else {
                                  setStudioSelectedIdx(studioFiles.map((_, i) => i));
                                }
                              }}
                              className="w-4 h-4 rounded accent-purple-500 cursor-pointer"
                            />
                          </th>
                          <th className="py-3 px-3 w-10">#</th>
                          <th className="py-3 px-3">{t("col_file")}</th>
                          <th className="py-3 px-3">{t("col_category")}</th>
                          <th className="py-3 px-3">{t("col_orig_size")}</th>
                          <th className="py-3 px-3">{t("col_status")}</th>
                          <th className="py-3 px-3">Output</th>
                        </tr>
                      </thead>
                      <tbody
                        className={`divide-y ${
                          isLight ? "divide-slate-100" : "divide-[#1f2330]"
                        }`}
                      >
                        {studioFiles.map((item, idx) => {
                          const isSel = studioSelectedIdx.includes(idx);
                          const isDropTarget =
                            dragRow?.scope === "studio" && dragOverIdx === idx;
                          return (
                            <tr
                              key={item.path}
                              draggable={!studioRunning}
                              onDragStart={(e) => {
                                setDragRow({ scope: "studio", index: idx });
                                e.dataTransfer.effectAllowed = "move";
                              }}
                              onDragOver={(e) => {
                                if (dragRow?.scope === "studio") {
                                  e.preventDefault();
                                  setDragOverIdx(idx);
                                }
                              }}
                              onDrop={(e) => {
                                if (dragRow?.scope === "studio") {
                                  e.preventDefault();
                                  e.stopPropagation();
                                  const from = dragRow.index;
                                  setDragRow(null);
                                  setDragOverIdx(null);
                                  reorderStudioFiles(from, idx);
                                }
                              }}
                              onDragEnd={() => {
                                setDragRow(null);
                                setDragOverIdx(null);
                              }}
                              onClick={() =>
                                setStudioSelectedIdx((prev) =>
                                  prev.includes(idx)
                                    ? prev.filter((x) => x !== idx)
                                    : [...prev, idx]
                                )
                              }
                              onDoubleClick={() =>
                                openInExplorer(
                                  item.output !== "—" ? item.output : item.path,
                                  true
                                )
                              }
                              className={`cursor-pointer transition-colors ${
                                isDropTarget ? "border-t-2 border-purple-500" : ""
                              } ${
                                isSel
                                  ? "bg-purple-500/20 font-semibold"
                                  : isLight
                                  ? "hover:bg-slate-50"
                                  : "hover:bg-white/[0.04]"
                              }`}
                            >
                              <td
                                className="py-2.5 px-2 text-center cursor-grab active:cursor-grabbing text-slate-400 hover:text-purple-500"
                                onClick={(e) => e.stopPropagation()}
                                title="Seret untuk ubah urutan"
                              >
                                <GripVertical className="w-4 h-4 mx-auto" />
                              </td>
                              <td
                                className="py-2.5 px-3 text-center"
                                onClick={(e) => e.stopPropagation()}
                              >
                                <input
                                  type="checkbox"
                                  checked={isSel}
                                  onChange={() =>
                                    setStudioSelectedIdx((prev) =>
                                      prev.includes(idx)
                                        ? prev.filter((x) => x !== idx)
                                        : [...prev, idx]
                                    )
                                  }
                                  className="w-4 h-4 rounded accent-purple-500 cursor-pointer"
                                />
                              </td>
                              <td className="py-2.5 px-3 text-slate-400">{idx + 1}</td>
                              <td className="py-2.5 px-3 font-medium">
                                {item.name}
                              </td>
                              <td className="py-2.5 px-3 uppercase text-xs text-slate-400">
                                {item.ext}
                              </td>
                              <td className="py-2.5 px-3">{item.size_fmt}</td>
                              <td className="py-2.5 px-3">
                                <span
                                  className={`px-2.5 py-0.5 rounded text-xs font-bold ${
                                    item.ok === true
                                      ? "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30"
                                      : item.ok === false
                                      ? "bg-rose-500/15 text-rose-600 dark:text-rose-400 border border-rose-500/30"
                                      : "bg-slate-500/15 text-slate-600 dark:text-zinc-300"
                                  }`}
                                >
                                {item.status}
                              </span>
                            </td>
                            <td className="py-2.5 px-4 text-xs truncate max-w-xs opacity-80">
                              {item.output}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
                </div>
              )}
            </div>
          )}

          {/* ----------------------------------------------------------------
              PAGE 3: 3-COLUMN EQUAL-HEIGHT ADVANCED SETTINGS PANEL
             ---------------------------------------------------------------- */}
          {activeNav === "settings" && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 items-stretch animate-fadeIn">
              {/* Card 1: Video (FFmpeg + GPU) */}
              <div className={`p-5 rounded-xl border flex flex-col justify-between space-y-4 ${cardCls}`}>
                <div className="space-y-4">
                  <div className={`flex items-center gap-2.5 pb-3 border-b ${dividerCls}`}>
                    <Film className="w-5 h-5 text-emerald-500" />
                    <h3 className="text-base font-heading font-bold text-emerald-600 dark:text-emerald-400">
                      {t("grp_video")}
                    </h3>
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_video_codec")} tip={t("tip_video_codec")} />
                    <select
                      value={settings.video_codec || "hevc"}
                      onChange={(e) => updateSetting({ video_codec: e.target.value })}
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    >
                      <option value="hevc" className={optionCls}>H.265 / HEVC (Best Size)</option>
                      <option value="h264" className={optionCls}>H.264 / AVC (Universal)</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_video_cq")} tip={t("tip_video_cq")} />
                    <input
                      type="number"
                      min={18}
                      max={35}
                      value={settings.video_cq ?? 24}
                      onChange={(e) =>
                        updateSetting({ video_cq: Number(e.target.value) })
                      }
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    />
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_video_preset")} tip={t("tip_video_preset")} />
                    <select
                      value={settings.video_preset || "balanced"}
                      onChange={(e) => updateSetting({ video_preset: e.target.value })}
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    >
                      <option value="fast" className={optionCls}>Fast (Cepat / p3)</option>
                      <option value="balanced" className={optionCls}>Balanced (Ideal / p5)</option>
                      <option value="high_efficiency" className={optionCls}>High Efficiency (Padat / p7)</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_video_res")} tip={t("tip_video_res")} />
                    <select
                      value={settings.video_max_res || "original"}
                      onChange={(e) => updateSetting({ video_max_res: e.target.value })}
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    >
                      <option value="original" className={optionCls}>Original Resolution</option>
                      <option value="8k" className={optionCls}>Max 8K UHD (7680×4320)</option>
                      <option value="4k" className={optionCls}>Max 4K UHD (3840×2160)</option>
                      <option value="2k" className={optionCls}>Max 2K QHD (2560×1440)</option>
                      <option value="1080p" className={optionCls}>Max 1080p Full HD</option>
                      <option value="720p" className={optionCls}>Max 720p HD</option>
                      <option value="480p" className={optionCls}>Max 480p SD</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_video_fps")} tip={t("tip_video_fps")} />
                    <select
                      value={settings.video_max_fps || "original"}
                      onChange={(e) => updateSetting({ video_max_fps: e.target.value })}
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    >
                      <option value="original" className={optionCls}>Original FPS</option>
                      <option value="60" className={optionCls}>Max 60 FPS</option>
                      <option value="30" className={optionCls}>Max 30 FPS (Hemat)</option>
                      <option value="24" className={optionCls}>Max 24 FPS (Cinema)</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_video_audio")} tip={t("tip_video_audio")} />
                    <select
                      value={settings.video_audio_mode || "aac_128k"}
                      onChange={(e) =>
                        updateSetting({ video_audio_mode: e.target.value })
                      }
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    >
                      <option value="aac_128k" className={optionCls}>AAC 128 kbps (Ideal)</option>
                      <option value="aac_192k" className={optionCls}>AAC 192 kbps (High)</option>
                      <option value="copy" className={optionCls}>Copy Original Audio</option>
                      <option value="mute" className={optionCls}>Mute (Remove Audio)</option>
                    </select>
                  </div>

                  <div className="pt-1.5 space-y-2.5">
                    <label className="flex items-center gap-2.5 text-sm cursor-pointer">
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
                      className="flex items-center gap-2.5 text-sm font-medium text-emerald-600 dark:text-emerald-400 cursor-pointer"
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
              <div className={`p-5 rounded-xl border flex flex-col justify-between space-y-4 ${cardCls}`}>
                <div className="space-y-4">
                  <div className={`flex items-center gap-2.5 pb-3 border-b ${dividerCls}`}>
                    <ImageIcon className="w-5 h-5 text-sky-500" />
                    <h3 className="text-base font-heading font-bold text-sky-600 dark:text-sky-400">
                      {t("grp_photo")}
                    </h3>
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_photo_mode")} tip={t("tip_photo_mode")} />
                    <select
                      value={settings.photo_mode || "quality"}
                      onChange={(e) => updateSetting({ photo_mode: e.target.value })}
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    >
                      <option value="quality" className={optionCls}>{t("photo_mode_quality")}</option>
                      <option value="target_range" className={optionCls}>{t("photo_mode_target")}</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_photo_quality")} tip={t("tip_photo_quality")} />
                    <input
                      type="number"
                      min={1}
                      max={100}
                      disabled={settings.photo_mode === "target_range"}
                      value={settings.photo_quality ?? 80}
                      onChange={(e) =>
                        updateSetting({ photo_quality: Number(e.target.value) })
                      }
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm disabled:opacity-40 ${inputCls}`}
                    />
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_photo_min_mb")} tip={t("tip_photo_mode")} />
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
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm disabled:opacity-40 ${inputCls}`}
                    />
                  </div>

                  <div className="grid grid-cols-[160px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_photo_max_mb")} tip={t("tip_photo_mode")} />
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
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm disabled:opacity-40 ${inputCls}`}
                    />
                  </div>

                  <div className="pt-2 space-y-2.5">
                    <label className="flex items-center gap-2.5 text-sm cursor-pointer">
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
                      className="flex items-center gap-2.5 text-sm cursor-pointer"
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
              <div className={`p-5 rounded-xl border flex flex-col justify-between space-y-4 ${cardCls}`}>
                <div className="space-y-4">
                  <div className={`flex items-center gap-2.5 pb-3 border-b ${dividerCls}`}>
                    <FileText className="w-5 h-5 text-amber-500" />
                    <h3 className="text-base font-heading font-bold text-amber-600 dark:text-amber-400">
                      {t("grp_pdf_office")}
                    </h3>
                  </div>

                  <div className="grid grid-cols-[165px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_pdf_preset")} tip={t("tip_pdf_preset")} />
                    <select
                      value={settings.pdf_preset || "balanced"}
                      onChange={(e) => updateSetting({ pdf_preset: e.target.value })}
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    >
                      <option value="high" className={optionCls}>{t("pdf_high")}</option>
                      <option value="balanced" className={optionCls}>{t("pdf_balanced")}</option>
                      <option value="extreme" className={optionCls}>{t("pdf_extreme")}</option>
                    </select>
                  </div>

                  <div className="grid grid-cols-[165px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight}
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
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    />
                  </div>

                  <div className="grid grid-cols-[165px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_audio_bitrate")} tip={t("tip_audio_gif")} />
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
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
                    />
                  </div>

                  <div className="grid grid-cols-[165px_1fr] items-center gap-2.5">
                    <InfoLabel isLight={isLight} label={t("lbl_gif_width")} tip={t("tip_audio_gif")} />
                    <input
                      type="number"
                      step={80}
                      min={240}
                      max={1920}
                      value={settings.gif_max_width ?? 800}
                      onChange={(e) =>
                        updateSetting({ gif_max_width: Number(e.target.value) })
                      }
                      className={`w-full px-3 py-1.5 rounded-lg border text-sm ${inputCls}`}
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
            <div className="h-full rounded-xl bg-[#090b10] border border-[#252936] p-4 font-mono text-xs text-emerald-400 overflow-y-auto space-y-1.5">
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
          className={`fixed z-50 w-68 py-1.5 rounded-xl backdrop-blur-xl border shadow-2xl text-sm ${
            isLight
              ? "bg-white/95 border-slate-300 text-slate-900"
              : "bg-[#181b24]/95 border-zinc-700 text-zinc-100"
          }`}
        >
          <button
            onClick={() => {
              const it = queue.find((q) => q.id === ctxMenu.clickedId);
              if (it) openPreviewForItem(it);
            }}
            className="w-full px-3.5 py-2 hover:bg-emerald-500/20 flex items-center gap-2.5 text-left"
          >
            <Eye className="w-4 h-4 text-emerald-500" />
            <span>{t("ctx_preview")}</span>
          </button>
          <button
            onClick={() => requestStartBatch(selectedIds)}
            className="w-full px-3.5 py-2 hover:bg-amber-500/20 flex items-center gap-2.5 text-left font-semibold text-amber-600 dark:text-amber-300"
          >
            <Bolt className="w-4 h-4 text-amber-500" />
            <span>
              {t("ctx_compress_selected", { count: selectedIds.length })}
            </span>
          </button>
          <button
            onClick={() => performQueueAction("reset_pending", selectedIds)}
            className="w-full px-3.5 py-2 hover:bg-sky-500/20 flex items-center gap-2.5 text-left"
          >
            <RotateCcw className="w-4 h-4 text-sky-500" />
            <span>{t("ctx_reset_pending")}</span>
          </button>
          <div className={`my-1 border-t ${dividerCls}`} />
          <button
            onClick={() => {
              const it = queue.find((q) => q.id === ctxMenu.clickedId);
              if (it) openInExplorer(it.file_path, true);
            }}
            className="w-full px-3.5 py-2 hover:bg-emerald-500/10 flex items-center gap-2.5 text-left"
          >
            <FolderOpen className="w-4 h-4 text-emerald-500" />
            <span>{t("ctx_open_source_dir")}</span>
          </button>
          <button
            onClick={() => {
              const it = queue.find((q) => q.id === ctxMenu.clickedId);
              if (it?.output_path) openInExplorer(it.output_path, true);
            }}
            className="w-full px-3.5 py-2 hover:bg-emerald-500/10 flex items-center gap-2.5 text-left"
          >
            <CheckCircle2 className="w-4 h-4 text-teal-500" />
            <span>{t("ctx_open_output_dir")}</span>
          </button>
          <div className={`my-1 border-t ${dividerCls}`} />
          <button
            onClick={() => setSelectedIds(queue.map((q) => q.id))}
            className="w-full px-3.5 py-2 hover:bg-emerald-500/10 flex items-center gap-2.5 text-left"
          >
            <ListChecks className="w-4 h-4 text-slate-400" />
            <span>{t("ctx_select_all")}</span>
          </button>
          <button
            onClick={() => performQueueAction("remove_selected", selectedIds)}
            className="w-full px-3.5 py-2 hover:bg-rose-500/20 text-rose-600 dark:text-rose-300 flex items-center gap-2.5 text-left"
          >
            <Trash2 className="w-4 h-4 text-rose-500" />
            <span>{t("ctx_remove_selected")}</span>
          </button>
        </div>
      )}

      {/* ====================================================================
          MODAL 1: ON-DEMAND FILE PREVIEW WITH PREV / NEXT NAVIGATION
         ==================================================================== */}
      {previewModal.open && (
        <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-md flex items-center justify-center p-6">
          <div
            className={`w-full max-w-4xl rounded-2xl border shadow-2xl overflow-hidden flex flex-col max-h-[90vh] ${
              isLight
                ? "bg-white border-slate-300 text-slate-900"
                : "bg-[#13161f] border-zinc-700/80 text-zinc-100"
            }`}
          >
            <div className={`px-5 py-3.5 border-b flex items-center justify-between ${dividerCls}`}>
              <div className="flex items-center gap-2.5 min-w-0">
                <Eye className="w-5 h-5 text-emerald-500 shrink-0" />
                <h3 className="text-base font-heading font-bold truncate">
                  {previewModal.data?.name || "Preview"}
                </h3>
              </div>
              <div className="flex items-center gap-3">
                <span className="px-2.5 py-0.5 rounded bg-amber-500/15 border border-amber-500/40 text-amber-600 dark:text-amber-300 text-xs font-bold">
                  {previewModal.index + 1} / {previewModal.items.length}
                </span>
                <button
                  onClick={() =>
                    setPreviewModal((p) => ({ ...p, open: false }))
                  }
                  className="p-1 rounded-lg hover:bg-slate-200 dark:hover:bg-zinc-800"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>

            {previewModal.data?.meta && (
              <div
                className={`px-5 py-2 border-b text-xs flex items-center justify-between ${
                  isLight
                    ? "bg-slate-50 border-slate-200 text-slate-600"
                    : "bg-[#0d0f16] border-zinc-800/80 text-zinc-400"
                }`}
              >
                <span>{previewModal.data.meta}</span>
                {previewModal.data.item?.saved_fmt &&
                  previewModal.data.item.saved_fmt !== "—" && (
                    <span className="text-emerald-600 dark:text-emerald-400 font-bold">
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
                  className="mt-4 px-4 py-2 rounded-lg bg-emerald-500 hover:bg-emerald-400 text-zinc-950 font-bold text-sm flex items-center gap-2 shadow-lg"
                >
                  <Play className="w-4 h-4 fill-zinc-950" />
                  <span>{t("preview_play_video")}</span>
                </button>
              )}
            </div>

            <div className={`px-5 py-3 border-t flex items-center justify-between ${dividerCls}`}>
              <div className="flex items-center gap-2">
                <button
                  disabled={previewModal.index <= 0}
                  onClick={() => navigatePreview(-1)}
                  className={`px-3.5 py-1.5 rounded-lg border disabled:opacity-40 text-sm font-semibold flex items-center gap-1 ${secBtnCls}`}
                >
                  <ChevronLeft className="w-4 h-4" />
                  <span>{t("preview_prev")}</span>
                </button>
                <button
                  disabled={
                    previewModal.index >= previewModal.items.length - 1
                  }
                  onClick={() => navigatePreview(1)}
                  className={`px-3.5 py-1.5 rounded-lg border disabled:opacity-40 text-sm font-semibold flex items-center gap-1 ${secBtnCls}`}
                >
                  <span>{t("preview_next")}</span>
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
              <button
                onClick={() => setPreviewModal((p) => ({ ...p, open: false }))}
                className={`px-4 py-1.5 rounded-lg border text-sm font-semibold ${secBtnCls}`}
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
          <div
            className={`w-full max-w-lg rounded-2xl border border-rose-500/60 shadow-2xl p-6 space-y-4 ${
              isLight ? "bg-white text-slate-900" : "bg-[#141720] text-zinc-100"
            }`}
          >
            <div className="flex items-center gap-3 p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-rose-600 dark:text-rose-300 font-heading font-bold text-base">
              <TriangleAlert className="w-5 h-5 text-rose-500 shrink-0" />
              <span>{t("confirm_title")}</span>
            </div>

            <p className="text-sm whitespace-pre-line leading-relaxed opacity-90">
              {t("confirm_msg")}
            </p>

            <label className="flex items-center gap-2.5 text-sm font-semibold text-amber-600 dark:text-amber-300 cursor-pointer">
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
              <label className="text-sm font-semibold">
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
                className={`w-full px-3 py-2 rounded-lg border-2 border-rose-500/70 text-center font-heading font-extrabold tracking-widest text-base focus:outline-none ${
                  isLight ? "bg-rose-50 text-slate-900" : "bg-[#0d0f15] text-white"
                }`}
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
                className={`px-4 py-2 rounded-lg border text-sm font-semibold ${secBtnCls}`}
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
                className="px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-500 disabled:opacity-40 text-white font-bold text-sm flex items-center gap-1.5"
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
      {(aboutModalOpen ||
        (batchState.last_summary &&
          (batchState.last_summary.done_count ?? 0) > 0)) && (
        <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-md flex items-center justify-center p-6">
          <div
            className={`w-full max-w-xl rounded-2xl border shadow-2xl p-6 space-y-4 ${
              isLight
                ? "bg-white border-slate-300 text-slate-900"
                : "bg-[#141720] border-zinc-700 text-zinc-100"
            }`}
          >
            {/* Brand Header with Custom Logo & Check for Update Button */}
            <div className="flex items-center justify-between gap-3 pb-2">
              <div className="flex items-center gap-3">
                <img
                  src="/logo.png"
                  alt="SawIt Logo"
                  className="w-12 h-12 object-contain drop-shadow"
                />
                <div>
                  <h3 className="text-lg font-heading font-extrabold">
                    SawIt Studio v2.0.1-beta
                  </h3>
                  <p className="text-xs opacity-75">{t("app_tagline")}</p>
                </div>
              </div>
              <button
                disabled={checkingUpdate || updateProgress?.state === "downloading" || updateProgress?.state === "installing"}
                onClick={() => checkForUpdates(false)}
                className={`px-3 py-1.5 rounded-lg border text-xs font-bold flex items-center gap-1.5 cursor-pointer disabled:opacity-50 ${secBtnCls}`}
              >
                <RefreshCw className={`w-3.5 h-3.5 text-emerald-500 ${checkingUpdate ? "animate-spin" : ""}`} />
                <span>{checkingUpdate ? "Mengecek..." : "Cek Update"}</span>
              </button>
            </div>

            {/* Update Status & Auto-Updater Card */}
            {updateInfo && (
              <div
                className={`p-3.5 rounded-xl border space-y-2 ${
                  updateInfo.update_available
                    ? isLight
                      ? "bg-sky-50 border-sky-300 text-sky-950"
                      : "bg-sky-500/10 border-sky-500/40 text-sky-100"
                    : isLight
                    ? "bg-slate-50 border-slate-200 text-slate-700"
                    : "bg-zinc-900/70 border-zinc-800 text-zinc-300"
                }`}
              >
                {updateInfo.ok === false ? (
                  <p className="text-xs font-medium text-rose-500">
                    Gagal mengecek pembaruan: {updateInfo.error}
                  </p>
                ) : updateInfo.update_available ? (
                  <>
                    <div className="flex items-center justify-between gap-2">
                      <div className="text-xs font-bold">
                        🎉 Versi baru tersedia:{" "}
                        <span className="text-emerald-600 dark:text-emerald-400">
                          v{updateInfo.latest_version}
                        </span>
                        {updateInfo.asset_size_fmt ? ` (${updateInfo.asset_size_fmt})` : ""}
                      </div>
                      {updateInfo.download_url ? (
                        <button
                          disabled={
                            updateProgress?.state === "downloading" ||
                            updateProgress?.state === "installing"
                          }
                          onClick={applyAutoUpdate}
                          className="px-3 py-1.5 rounded-lg bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50 text-zinc-950 font-extrabold text-xs flex items-center gap-1.5 cursor-pointer shrink-0"
                        >
                          <Download className="w-3.5 h-3.5" />
                          <span>Update Otomatis</span>
                        </button>
                      ) : (
                        <a
                          href={updateInfo.html_url}
                          target="_blank"
                          rel="noreferrer"
                          className="px-3 py-1.5 rounded-lg bg-sky-500 hover:bg-sky-400 text-white font-bold text-xs flex items-center gap-1 shrink-0"
                        >
                          <ExternalLink className="w-3.5 h-3.5" />
                          <span>Unduh Rilis</span>
                        </a>
                      )}
                    </div>
                    {updateInfo.release_notes && (
                      <p className="text-[11px] opacity-80 max-h-20 overflow-y-auto whitespace-pre-line border-t border-current/10 pt-1.5">
                        {updateInfo.release_notes}
                      </p>
                    )}
                    {updateProgress && updateProgress.state !== "idle" && (
                      <div className="space-y-1 pt-1">
                        <div className="flex justify-between text-[11px] font-bold">
                          <span>{updateProgress.message}</span>
                          <span>
                            {updateProgress.progress_pct}% ({updateProgress.downloaded_fmt} / {updateProgress.total_fmt})
                          </span>
                        </div>
                        <div className="h-2 w-full rounded-full bg-black/20 overflow-hidden">
                          <div
                            className="h-full bg-emerald-500 transition-all duration-200"
                            style={{ width: `${updateProgress.progress_pct}%` }}
                          />
                        </div>
                      </div>
                    )}
                  </>
                ) : (
                  <div className="text-xs font-medium flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0" />
                    <span>
                      Aplikasi sudah versi terbaru (v{updateInfo.current_version}).
                    </span>
                  </div>
                )}
              </div>
            )}

            {batchState.last_summary &&
              (batchState.last_summary.done_count ?? 0) > 0 && (
              <div className="p-4 rounded-xl bg-emerald-500/15 border border-emerald-500/40 space-y-1.5">
                <div className="flex items-center gap-2 text-emerald-700 dark:text-emerald-300 font-heading font-extrabold text-base">
                  <CheckCircle2 className="w-5 h-5 text-emerald-500" />
                  <span>
                    {t("summary_headline", {
                      saved: batchState.last_summary.saved_fmt,
                      percent: batchState.last_summary.saved_percent,
                      seconds: batchState.last_summary.elapsed_seconds,
                    })}
                  </span>
                </div>
                <p className="text-sm whitespace-pre-line opacity-90">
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
              <div className="flex items-center gap-2 text-amber-700 dark:text-amber-300 font-heading font-bold text-base">
                <Award className="w-5 h-5 text-amber-500" />
                <span>
                  {t("footer_lifetime", {
                    saved: lifeStats.lifetime_saved_fmt || "0 B",
                    count: lifeStats.total_files_compressed || 0,
                  })}
                </span>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-xs font-medium opacity-90">
                <div>🎬 Video: {lifeStats.video_saved_fmt || "0 B"}</div>
                <div>🖼️ Photo: {lifeStats.photo_saved_fmt || "0 B"}</div>
                <div>📄 PDF: {lifeStats.pdf_saved_fmt || "0 B"}</div>
                <div>📊 Office: {lifeStats.office_saved_fmt || "0 B"}</div>
                <div>🎵 Audio/GIF: {lifeStats.audio_gif_saved_fmt || "0 B"}</div>
              </div>
            </div>

            <p className="text-sm leading-relaxed whitespace-pre-line opacity-90">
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
                className="flex-1 py-2.5 px-4 rounded-xl bg-gradient-to-r from-amber-500 to-amber-400 hover:from-amber-400 hover:to-yellow-300 text-zinc-950 font-heading font-extrabold text-sm flex items-center justify-center gap-2 shadow-lg"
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
                className="py-2.5 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-sm flex items-center gap-1.5"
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
                className={`py-2.5 px-3.5 rounded-xl border font-semibold text-sm flex items-center gap-1.5 ${secBtnCls}`}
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
                className={`px-5 py-2 rounded-lg border text-sm font-bold ${secBtnCls}`}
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
  isLight,
  onClick,
  icon,
  label,
  badge,
  badgeColor = "emerald",
}: {
  active: boolean;
  isLight: boolean;
  onClick: () => void;
  icon: React.ReactNode;
  label: string;
  badge?: string;
  badgeColor?: "emerald" | "purple" | "sky" | "rose" | "amber";
}) {
  const badgeStyles: Record<string, string> = isLight
    ? {
        emerald: "bg-emerald-100 text-emerald-800 border-emerald-300",
        purple: "bg-purple-100 text-purple-800 border-purple-300",
        sky: "bg-sky-100 text-sky-800 border-sky-300",
        rose: "bg-rose-100 text-rose-800 border-rose-300",
        amber: "bg-amber-100 text-amber-800 border-amber-300",
      }
    : {
        emerald: "bg-emerald-500/15 text-emerald-400 border-emerald-500/35",
        purple: "bg-purple-500/15 text-purple-400 border-purple-500/35",
        sky: "bg-sky-500/15 text-sky-400 border-sky-500/35",
        rose: "bg-rose-500/15 text-rose-400 border-rose-500/35",
        amber: "bg-amber-500/15 text-amber-400 border-amber-500/35",
      };

  return (
    <button
      onClick={onClick}
      className={`w-full px-3 py-2.5 rounded-lg flex items-center justify-between text-sm transition-all duration-150 group cursor-pointer ${
        active
          ? isLight
            ? "bg-gradient-to-r from-emerald-100/90 via-emerald-50 to-transparent text-emerald-950 font-bold border-l-[3px] border-emerald-600 shadow-xs"
            : "bg-gradient-to-r from-emerald-500/20 via-[#222633] to-transparent text-white font-bold border-l-[3px] border-emerald-400 shadow-sm"
          : isLight
          ? "text-slate-600 hover:text-slate-950 hover:bg-slate-100 font-medium"
          : "text-zinc-400 hover:text-zinc-100 hover:bg-white/[0.04] font-medium"
      }`}
    >
      <div className="flex items-center gap-2.5 truncate">
        <span className="group-hover:scale-110 transition-transform">{icon}</span>
        <span className="truncate">{label}</span>
      </div>
      {badge && (
        <span
          className={`text-[10px] font-heading font-extrabold px-1.5 py-0.5 rounded border ${badgeStyles[badgeColor]}`}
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
  isLight,
  icon,
  onClick,
}: {
  title: string;
  desc: string;
  badge: string;
  accent: "emerald" | "purple" | "sky" | "rose" | "teal" | "amber";
  isLight: boolean;
  icon: React.ReactNode;
  onClick: () => void;
}) {
  const accentMap: Record<
    string,
    { box: string; badge: string; glowDark: string; glowLight: string }
  > = {
    emerald: {
      box: isLight
        ? "bg-emerald-50 border-emerald-300"
        : "bg-emerald-500/15 border-emerald-500/40",
      badge: isLight
        ? "bg-emerald-100 text-emerald-800 border-emerald-300"
        : "bg-emerald-500/15 text-emerald-300 border-emerald-500/35",
      glowDark: "hover:border-emerald-500/70 from-emerald-500/[0.07]",
      glowLight: "hover:border-emerald-500 from-emerald-50/70",
    },
    purple: {
      box: isLight
        ? "bg-purple-50 border-purple-300"
        : "bg-purple-500/15 border-purple-500/40",
      badge: isLight
        ? "bg-purple-100 text-purple-800 border-purple-300"
        : "bg-purple-500/15 text-purple-300 border-purple-500/35",
      glowDark: "hover:border-purple-500/70 from-purple-500/[0.07]",
      glowLight: "hover:border-purple-500 from-purple-50/70",
    },
    sky: {
      box: isLight
        ? "bg-sky-50 border-sky-300"
        : "bg-sky-500/15 border-sky-500/40",
      badge: isLight
        ? "bg-sky-100 text-sky-800 border-sky-300"
        : "bg-sky-500/15 text-sky-300 border-sky-500/35",
      glowDark: "hover:border-sky-500/70 from-sky-500/[0.07]",
      glowLight: "hover:border-sky-500 from-sky-50/70",
    },
    rose: {
      box: isLight
        ? "bg-rose-50 border-rose-300"
        : "bg-rose-500/15 border-rose-500/40",
      badge: isLight
        ? "bg-rose-100 text-rose-800 border-rose-300"
        : "bg-rose-500/15 text-rose-300 border-rose-500/35",
      glowDark: "hover:border-rose-500/70 from-rose-500/[0.07]",
      glowLight: "hover:border-rose-500 from-rose-50/70",
    },
    teal: {
      box: isLight
        ? "bg-teal-50 border-teal-300"
        : "bg-teal-500/15 border-teal-500/40",
      badge: isLight
        ? "bg-teal-100 text-teal-800 border-teal-300"
        : "bg-teal-500/15 text-teal-300 border-teal-500/35",
      glowDark: "hover:border-teal-500/70 from-teal-500/[0.07]",
      glowLight: "hover:border-teal-500 from-teal-50/70",
    },
    amber: {
      box: isLight
        ? "bg-amber-50 border-amber-300"
        : "bg-amber-500/15 border-amber-500/40",
      badge: isLight
        ? "bg-amber-100 text-amber-800 border-amber-300"
        : "bg-amber-500/15 text-amber-300 border-amber-500/35",
      glowDark: "hover:border-amber-500/70 from-amber-500/[0.07]",
      glowLight: "hover:border-amber-500 from-amber-50/70",
    },
  };

  const st = accentMap[accent];

  return (
    <div
      onClick={onClick}
      className={`group bento-card-glow p-5 rounded-xl bg-gradient-to-br border cursor-pointer flex flex-col justify-between min-h-[156px] ${
        isLight
          ? `${st.glowLight} via-white to-white border-slate-200/90 shadow-sm hover:shadow-lg`
          : `${st.glowDark} via-[#161922] to-[#14171f] border-[#262a36] hover:shadow-2xl`
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <div
            className={`w-11 h-11 rounded-xl border flex items-center justify-center shrink-0 group-hover:scale-105 transition-transform ${st.box}`}
          >
            {icon}
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <h3
              className={`text-base font-heading font-extrabold tracking-wide ${
                isLight
                  ? "text-slate-900 group-hover:text-emerald-800"
                  : "text-zinc-100 group-hover:text-white"
              }`}
            >
              {title}
            </h3>
            <span
              className={`text-[10px] font-heading font-extrabold px-2 py-0.5 rounded border ${st.badge}`}
            >
              {badge}
            </span>
          </div>
        </div>

        <div
          className={`w-8 h-8 rounded-lg border flex items-center justify-center shrink-0 transition-colors ${
            isLight
              ? "border-slate-200 bg-slate-50 group-hover:border-emerald-500 group-hover:bg-emerald-50"
              : "border-zinc-700/80 bg-zinc-900/60 group-hover:border-emerald-400/70"
          }`}
        >
          <ArrowRight
            className={`w-4 h-4 group-hover:translate-x-0.5 transition-all ${
              isLight
                ? "text-slate-500 group-hover:text-emerald-700"
                : "text-zinc-400 group-hover:text-emerald-300"
            }`}
          />
        </div>
      </div>

      <p
        className={`mt-3 text-sm leading-relaxed ${
          isLight
            ? "text-slate-600 group-hover:text-slate-800"
            : "text-zinc-400 group-hover:text-zinc-300"
        }`}
      >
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
      <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md bg-emerald-500/15 border border-emerald-500/35 text-emerald-700 dark:text-emerald-300 font-semibold text-xs">
        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
        <span>
          {t("status_done")} {message ? `(${message})` : ""}
        </span>
      </span>
    );
  }
  if (status === "PROCESSING") {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md bg-sky-500/15 border border-sky-500/35 text-sky-700 dark:text-sky-300 font-semibold text-xs">
        <Loader2 className="w-3.5 h-3.5 text-sky-500 animate-spin" />
        <span>{t("status_processing")}</span>
      </span>
    );
  }
  if (status === "SKIPPED") {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md bg-amber-500/15 border border-amber-500/35 text-amber-700 dark:text-amber-300 font-semibold text-xs">
        <span>
          {t("status_skipped")} {message ? `- ${message}` : ""}
        </span>
      </span>
    );
  }
  if (status === "FAILED") {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md bg-rose-500/15 border border-rose-500/35 text-rose-700 dark:text-rose-300 font-semibold text-xs">
        <span>
          {t("status_failed")} {message ? `: ${message}` : ""}
        </span>
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md bg-slate-500/15 border border-slate-500/30 text-slate-600 dark:text-zinc-400 font-medium text-xs">
      <span>{t("status_pending")}</span>
    </span>
  );
}
