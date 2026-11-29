"""
SawIt (Saw it) — Internationalization (i18n) Module
Supports 6 languages with auto-locale detection and live switching:
- id: Bahasa Indonesia (id_ID)
- ms: Bahasa Melayu (ms_MY, ms_BN, ms_SG)
- en: English (US) (en_US, fallback default)
- es: Español (es_ES, es_MX, es_*)
- ru: Русский (ru_RU, ru_*)
- zh: 中文 / Simplified Chinese (zh_CN, zh_SG, zh_*)
"""
import locale
import os
from typing import Callable, Dict, List

SUPPORTED_LANGUAGES: Dict[str, str] = {
    "id": "[ID] Bahasa Indonesia",
    "ms": "[MY] Bahasa Melayu",
    "en": "[US] English (US)",
    "es": "[ES] Español",
    "ru": "[RU] Русский",
    "zh": "[CN] 中文 (简体)",
}

OVERWRITE_KEYWORDS: Dict[str, str] = {
    "id": "TIMPA",
    "ms": "TIMPA",
    "en": "OVERWRITE",
    "es": "SOBRESCRIBIR",
    "ru": "ПЕРЕЗАПИСАТЬ",
    "zh": "覆盖",
}

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "id": {
        "app_tagline": "Peras Ukuran File, Jaga Kualitasnya — 100% Lokal & Privat di PC Anda.",
        "drop_title": "Tarik & Lepas File atau Folder ke Sini",
        "drop_subtitle": "Mendukung Video, Foto, PDF, Dokumen Office (DOCX/PPTX/XLSX), Audio & GIF (100% Offline)",
        "btn_add_files": "Tambah File",
        "btn_add_folder": "Tambah Folder",
        "btn_clear_queue": "Bersihkan Antrean",
        "btn_start": "Mulai Peras (Saw It!)",
        "btn_pause": "Jeda",
        "btn_resume": "Lanjutkan",
        "btn_cancel": "Batalkan",
        "btn_support": "Traktir Kopi via Saweria / Trakteer",
        "btn_about_support": "Tentang & Dukung SawIt",
        "btn_theme_toggle": "Tema",
        "lbl_language": "Bahasa:",
        "lbl_profile": "Profil / Preset:",
        "lbl_output_mode": "Mode Output:",
        "mode_safe_copy": "Salinan Aman (Sub-folder / Suffix)",
        "mode_overwrite": "Timpa File Original (In-Place Atomic Overwrite)",
        "lbl_categories": "Filter Kategori Aktif:",
        "cat_video": "Video",
        "cat_photo": "Foto / Gambar",
        "cat_pdf": "PDF",
        "cat_office": "Office (Word/PPT/Excel)",
        "cat_audio_gif": "Audio & GIF",
        "lbl_min_size": "Abaikan file di bawah (KB):",
        "chk_skip_compressed": "Lewati file yang sudah pernah dikompresi",
        "tab_queue": "Antrean Kompresi",
        "tab_settings": "Pengaturan Detail",
        "tab_logs": "Log Aktivitas",
        "col_file": "Nama File",
        "col_category": "Kategori",
        "col_orig_size": "Ukuran Awal",
        "col_new_size": "Ukuran Akhir",
        "col_saved": "Dihemat",
        "col_status": "Status",
        "status_pending": "MENUNGGU",
        "status_processing": "MEMPROSES...",
        "status_done": "SELESAI",
        "status_skipped": "DILEWATI (Optimal)",
        "status_failed": "GAGAL",
        "footer_lifetime": "Total Ruang Dihemat oleh SawIt: {saved} ({count} File)",
        "footer_session": "Sesi Ini: {saved} ({percent}%)",
        "hw_badge": "Akselerasi: {hw}",
        "overwrite_keyword": "TIMPA",
        "confirm_title": "PERINGATAN KERAS: Mode Timpa File Original",
        "confirm_msg": (
            "Anda memilih mode TIMPA FILE ORIGINAL (In-Place Overwrite).\n\n"
            "• File asli akan digantikan secara permanen oleh versi terkompresi.\n"
            "• SawIt menggunakan Atomic Replacement & Smart Size Guard (file asli aman jika gagal atau jika hasil lebih besar).\n"
            "• Pastikan Anda sudah memahami risiko ini sebelum melanjutkan."
        ),
        "confirm_checkbox": "Saya mengerti bahwa file original akan ditimpa secara permanen.",
        "confirm_input_label": "Ketik kata kunci \"{keyword}\" di bawah ini untuk mengaktifkan tombol eksekusi:",
        "confirm_btn_proceed": "Ya, Timpa & Mulai Kompresi",
        "confirm_btn_cancel": "Batal",
        "summary_title": "Kompresi Batch Selesai!",
        "summary_headline": "Selesai! Anda baru saja menghemat {saved} ({percent}%) dalam {seconds} detik.",
        "summary_details": (
            "Total File Diproses: {total} | Berhasil: {done} | Dilewati (Sudah Optimal): {skipped} | Gagal: {failed}\n"
            "Ukuran Awal: {orig_size}  ➔  Ukuran Akhir: {new_size}"
        ),
        "summary_support_pitch": (
            "SawIt 100% gratis, tanpa iklan, dan memproses seluruh file secara privat di PC Anda.\n"
            "Jika SawIt membantu menghemat ruang penyimpanan & waktu kerja Anda, dukung pengembangan proyek ini:"
        ),
        "btn_close": "Tutup",
        "profile_default_public": "Default Public (Salinan Aman - Balanced)",
        "profile_high_quality": "High Quality (Visual Tajam ~40-60%)",
        "profile_balanced": "Balanced Recommended (Hemat ~70-80%)",
        "profile_extreme": "Extreme Squeeze (Ukuran Sekecil Mungkin)",
        "profile_production": "Production Overwrite (Video CQ24 + Foto 1-2MB)",
        "grp_video": "Pengaturan Video (FFmpeg + GPU)",
        "grp_photo": "Pengaturan Foto / Gambar",
        "grp_pdf_office": "Pengaturan Dokumen PDF & Office",
        "lbl_video_codec": "Codec Video:",
        "lbl_video_cq": "Kualitas CQ / CRF (18=Tajam, 24=Ideal, 30=Kecil):",
        "lbl_video_res": "Batas Resolusi:",
        "lbl_video_audio": "Audio:",
        "lbl_photo_mode": "Mode Kompresi Foto:",
        "photo_mode_quality": "Persentase Kualitas (1-100%)",
        "photo_mode_target": "Target Rentang Ukuran (Min - Max MB)",
        "lbl_photo_quality": "Kualitas Foto (%):",
        "lbl_photo_min_mb": "Target Min (MB):",
        "lbl_photo_max_mb": "Target Max (MB):",
        "chk_heic_to_jpg": "Konversi otomatis .HEIC ke .JPG",
        "chk_png_quant": "Smart PNG Quantization (Hemat hingga 70% dengan transparansi)",
        "lbl_pdf_preset": "Preset Kompresi PDF:",
        "pdf_high": "High Quality (150 DPI)",
        "pdf_balanced": "Balanced (120 DPI - Direkomendasikan)",
        "pdf_extreme": "Extreme Squeeze (72 DPI)",
        "lbl_office_quality": "Kualitas Gambar Internal Office (%):",
        "msg_no_files": "Antrean masih kosong. Tambahkan file atau folder terlebih dahulu.",
        "msg_added_files": "Berhasil menambahkan {count} file ke antrean.",
        "empty_queue_title": "Belum Ada File di Antrean",
        "empty_queue_hint": "Tarik & lepas file/folder ke area di atas, atau klik tombol 'Tambah File' / 'Tambah Folder' untuk mulai memeras ukuran file.",
    },
    "ms": {
        "app_tagline": "Perah Saiz Fail, Kekalkan Kualiti — 100% Lokal & Peribadi di PC Anda.",
        "drop_title": "Seret & Lepas Fail atau Folder ke Sini",
        "drop_subtitle": "Menyokong Video, Foto, PDF, Dokumen Office (DOCX/PPTX/XLSX), Audio & GIF (100% Luar Talian)",
        "btn_add_files": "Tambah Fail",
        "btn_add_folder": "Tambah Folder",
        "btn_clear_queue": "Kosongkan Giliran",
        "btn_start": "Mula Mampat (Saw It!)",
        "btn_pause": "Jeda",
        "btn_resume": "Sambung",
        "btn_cancel": "Batal",
        "btn_support": "Sokong SawIt (Ko-fi / Saweria)",
        "btn_about_support": "Mengenai & Sokong SawIt",
        "btn_theme_toggle": "Tema",
        "lbl_language": "Bahasa:",
        "lbl_profile": "Profil / Pratetap:",
        "lbl_output_mode": "Mod Output:",
        "mode_safe_copy": "Salinan Selamat (Sub-folder / Akhiran)",
        "mode_overwrite": "Timpa Fail Asal (In-Place Atomic Overwrite)",
        "lbl_categories": "Penapis Kategori Aktif:",
        "cat_video": "Video",
        "cat_photo": "Foto / Imej",
        "cat_pdf": "PDF",
        "cat_office": "Office (Word/PPT/Excel)",
        "cat_audio_gif": "Audio & GIF",
        "lbl_min_size": "Abaikan fail di bawah (KB):",
        "chk_skip_compressed": "Langkau fail yang telah dimampatkan",
        "tab_queue": "Giliran Mampatan",
        "tab_settings": "Tetapan Terperinci",
        "tab_logs": "Log Aktiviti",
        "col_file": "Nama Fail",
        "col_category": "Kategori",
        "col_orig_size": "Saiz Asal",
        "col_new_size": "Saiz Akhir",
        "col_saved": "Dijimatkan",
        "col_status": "Status",
        "status_pending": "MENUNGGU",
        "status_processing": "MEMPROSES...",
        "status_done": "SELESAI",
        "status_skipped": "DILANGKAU (Optimum)",
        "status_failed": "GAGAL",
        "footer_lifetime": "Jumlah Ruang Dijimatkan oleh SawIt: {saved} ({count} Fail)",
        "footer_session": "Sesi Ini: {saved} ({percent}%)",
        "hw_badge": "Pecutan: {hw}",
        "overwrite_keyword": "TIMPA",
        "confirm_title": "AMARAN KERAS: Mod Timpa Fail Asal",
        "confirm_msg": (
            "Anda telah memilih mod TIMPA FAIL ASAL (In-Place Overwrite).\n\n"
            "• Fail asal akan digantikan secara kekal dengan versi termampat.\n"
            "• SawIt menggunakan Atomic Replacement & Smart Size Guard (fail asal selamat jika gagal atau saiz lebih besar).\n"
            "• Sila pastikan anda faham risiko ini sebelum meneruskan."
        ),
        "confirm_checkbox": "Saya faham bahawa fail asal akan ditimpa secara kekal.",
        "confirm_input_label": "Taip kata kunci \"{keyword}\" di bawah untuk mengaktifkan butang pelaksanaan:",
        "confirm_btn_proceed": "Ya, Timpa & Mula Mampatan",
        "confirm_btn_cancel": "Batal",
        "summary_title": "Mampatan Kelompok Selesai!",
        "summary_headline": "Selesai! Anda baru sahaja menjimatkan {saved} ({percent}%) dalam {seconds} saat.",
        "summary_details": (
            "Jumlah Fail Diproses: {total} | Berjaya: {done} | Dilangkau (Sudah Optimum): {skipped} | Gagal: {failed}\n"
            "Saiz Asal: {orig_size}  ➔  Saiz Akhir: {new_size}"
        ),
        "summary_support_pitch": (
            "SawIt adalah 100% percuma, tiada iklan, dan memproses semua fail secara peribadi di PC anda.\n"
            "Jika SawIt membantu menjimatkan ruang storan & masa kerja anda, sokong pembangunan projek ini:"
        ),
        "btn_close": "Tutup",
        "profile_default_public": "Default Public (Salinan Selamat - Balanced)",
        "profile_high_quality": "High Quality (Visual Tajam ~40-60%)",
        "profile_balanced": "Balanced Recommended (Jimat ~70-80%)",
        "profile_extreme": "Extreme Squeeze (Saiz Sekecil Mungkin)",
        "profile_production": "Production Overwrite (Video CQ24 + Foto 1-2MB)",
        "grp_video": "Tetapan Video (FFmpeg + GPU)",
        "grp_photo": "Tetapan Foto / Imej",
        "grp_pdf_office": "Tetapan Dokumen PDF & Office",
        "lbl_video_codec": "Codec Video:",
        "lbl_video_cq": "Kualiti CQ / CRF (18=Tajam, 24=Ideal, 30=Kecil):",
        "lbl_video_res": "Had Resolusi:",
        "lbl_video_audio": "Audio:",
        "lbl_photo_mode": "Mod Mampatan Foto:",
        "photo_mode_quality": "Peratusan Kualiti (1-100%)",
        "photo_mode_target": "Sasaran Julat Saiz (Min - Max MB)",
        "lbl_photo_quality": "Kualiti Foto (%):",
        "lbl_photo_min_mb": "Sasaran Min (MB):",
        "lbl_photo_max_mb": "Sasaran Max (MB):",
        "chk_heic_to_jpg": "Tukar automatik .HEIC ke .JPG",
        "chk_png_quant": "Smart PNG Quantization (Jimat sehingga 70% dengan ketelusan)",
        "lbl_pdf_preset": "Pratetap Mampatan PDF:",
        "pdf_high": "High Quality (150 DPI)",
        "pdf_balanced": "Balanced (120 DPI - Disyorkan)",
        "pdf_extreme": "Extreme Squeeze (72 DPI)",
        "lbl_office_quality": "Kualiti Imej Dalaman Office (%):",
        "msg_no_files": "Giliran masih kosong. Sila tambah fail atau folder terlebih dahulu.",
        "msg_added_files": "Berjaya menambah {count} fail ke dalam giliran.",
        "empty_queue_title": "Tiada Fail Dalam Giliran",
        "empty_queue_hint": "Seret & lepas fail/folder ke kawasan di atas, atau klik 'Tambah Fail' / 'Tambah Folder' untuk mula memampatkan fail.",
    },
    "en": {
        "app_tagline": "See bloated files? Saw It. Squeeze media & documents locally.",
        "drop_title": "Drag & Drop Files or Folders Here",
        "drop_subtitle": "Supports Video, Photo, PDF, Office Docs (DOCX/PPTX/XLSX), Audio & GIF (100% Offline & Private)",
        "btn_add_files": "Add Files",
        "btn_add_folder": "Add Folder",
        "btn_clear_queue": "Clear Queue",
        "btn_start": "Start Squeezing (Saw It!)",
        "btn_pause": "Pause",
        "btn_resume": "Resume",
        "btn_cancel": "Cancel",
        "btn_support": "Buy Me a Coffee / Ko-fi",
        "btn_about_support": "About & Support SawIt",
        "btn_theme_toggle": "Theme",
        "lbl_language": "Language:",
        "lbl_profile": "Profile / Preset:",
        "lbl_output_mode": "Output Mode:",
        "mode_safe_copy": "Safe Copy (Subfolder / Suffix)",
        "mode_overwrite": "In-Place Overwrite (Replace Original Files)",
        "lbl_categories": "Active Category Filters:",
        "cat_video": "Video",
        "cat_photo": "Photo / Image",
        "cat_pdf": "PDF",
        "cat_office": "Office (Word/PPT/Excel)",
        "cat_audio_gif": "Audio & GIF",
        "lbl_min_size": "Ignore files smaller than (KB):",
        "chk_skip_compressed": "Skip already compressed files",
        "tab_queue": "Compression Queue",
        "tab_settings": "Advanced Settings",
        "tab_logs": "Activity Logs",
        "col_file": "File Name",
        "col_category": "Category",
        "col_orig_size": "Original Size",
        "col_new_size": "New Size",
        "col_saved": "Saved",
        "col_status": "Status",
        "status_pending": "PENDING",
        "status_processing": "PROCESSING...",
        "status_done": "DONE",
        "status_skipped": "SKIPPED (Optimal)",
        "status_failed": "FAILED",
        "footer_lifetime": "Lifetime Space Saved by SawIt: {saved} ({count} Files)",
        "footer_session": "This Session: {saved} ({percent}%)",
        "hw_badge": "Hardware: {hw}",
        "overwrite_keyword": "OVERWRITE",
        "confirm_title": "STRICT WARNING: In-Place Overwrite Mode",
        "confirm_msg": (
            "You selected IN-PLACE OVERWRITE mode.\n\n"
            "• Original files will be permanently replaced by their compressed versions.\n"
            "• SawIt uses Atomic Replacement & Smart Size Guard (originals remain untouched if compression fails or output is larger).\n"
            "• Please confirm you understand this before proceeding."
        ),
        "confirm_checkbox": "I understand that original files will be permanently overwritten.",
        "confirm_input_label": "Type \"{keyword}\" below to unlock the execution button:",
        "confirm_btn_proceed": "Yes, Overwrite & Start Compression",
        "confirm_btn_cancel": "Cancel",
        "summary_title": "Batch Compression Complete!",
        "summary_headline": "Done! You just saved {saved} ({percent}%) in {seconds} seconds.",
        "summary_details": (
            "Total Processed: {total} | Succeeded: {done} | Skipped (Already Optimal): {skipped} | Failed: {failed}\n"
            "Original Size: {orig_size}  ➔  Final Size: {new_size}"
        ),
        "summary_support_pitch": (
            "SawIt is 100% free, ad-free, and processes all your files privately on your local machine.\n"
            "If SawIt saved you disk space and time, consider supporting its development:"
        ),
        "btn_close": "Close",
        "profile_default_public": "Default Public (Safe Copy - Balanced)",
        "profile_high_quality": "High Quality (Sharp Visuals ~40-60%)",
        "profile_balanced": "Balanced Recommended (Save ~70-80%)",
        "profile_extreme": "Extreme Squeeze (Smallest Size)",
        "profile_production": "Production Overwrite (Video CQ24 + Photo 1-2MB)",
        "grp_video": "Video Settings (FFmpeg + GPU)",
        "grp_photo": "Photo / Image Settings",
        "grp_pdf_office": "PDF & Office Document Settings",
        "lbl_video_codec": "Video Codec:",
        "lbl_video_cq": "CQ / CRF Quality (18=Sharp, 24=Ideal, 30=Small):",
        "lbl_video_res": "Max Resolution:",
        "lbl_video_audio": "Audio Mode:",
        "lbl_photo_mode": "Photo Compression Mode:",
        "photo_mode_quality": "Quality Percentage (1-100%)",
        "photo_mode_target": "Target Size Range (Min - Max MB)",
        "lbl_photo_quality": "Photo Quality (%):",
        "lbl_photo_min_mb": "Target Min (MB):",
        "lbl_photo_max_mb": "Target Max (MB):",
        "chk_heic_to_jpg": "Auto-convert .HEIC to .JPG",
        "chk_png_quant": "Smart PNG Quantization (Up to 70% smaller with alpha)",
        "lbl_pdf_preset": "PDF Compression Preset:",
        "pdf_high": "High Quality (150 DPI)",
        "pdf_balanced": "Balanced (120 DPI - Recommended)",
        "pdf_extreme": "Extreme Squeeze (72 DPI)",
        "lbl_office_quality": "Office Embedded Image Quality (%):",
        "msg_no_files": "Queue is empty. Please add files or folders first.",
        "msg_added_files": "Added {count} files to the queue.",
        "empty_queue_title": "No Files in Compression Queue",
        "empty_queue_hint": "Drag & drop files or folders into the zone above, or click 'Add Files' / 'Add Folder' to start squeezing.",
    },
    "es": {
        "app_tagline": "¿Archivos gigantes? ¡Saw It! Comprime multimedia y documentos 100% en local.",
        "drop_title": "Arrastra y Suelta Archivos o Carpetas Aquí",
        "drop_subtitle": "Soporta Video, Fotos, PDF, Office (DOCX/PPTX/XLSX), Audio y GIF (100% Sin Conexión)",
        "btn_add_files": "Añadir Archivos",
        "btn_add_folder": "Añadir Carpeta",
        "btn_clear_queue": "Limpiar Cola",
        "btn_start": "Comprimir Ahora (Saw It!)",
        "btn_pause": "Pausar",
        "btn_resume": "Reanudar",
        "btn_cancel": "Cancelar",
        "btn_support": "Apoyar en Ko-fi / Buy Me a Coffee",
        "btn_about_support": "Acerca de y Apoyar a SawIt",
        "btn_theme_toggle": "Tema",
        "lbl_language": "Idioma:",
        "lbl_profile": "Perfil / Ajuste:",
        "lbl_output_mode": "Modo de Salida:",
        "mode_safe_copy": "Copia Segura (Subcarpeta / Sufijo)",
        "mode_overwrite": "Sobrescribir Originales (In-Place Atomic Overwrite)",
        "lbl_categories": "Filtros de Categoría Activos:",
        "cat_video": "Video",
        "cat_photo": "Foto / Imagen",
        "cat_pdf": "PDF",
        "cat_office": "Office (Word/PPT/Excel)",
        "cat_audio_gif": "Audio y GIF",
        "lbl_min_size": "Ignorar archivos menores de (KB):",
        "chk_skip_compressed": "Omitir archivos ya comprimidos",
        "tab_queue": "Cola de Compresión",
        "tab_settings": "Ajustes Avanzados",
        "tab_logs": "Registro de Actividad",
        "col_file": "Archivo",
        "col_category": "Categoría",
        "col_orig_size": "Tamaño Original",
        "col_new_size": "Tamaño Nuevo",
        "col_saved": "Ahorrado",
        "col_status": "Estado",
        "status_pending": "PENDIENTE",
        "status_processing": "PROCESANDO...",
        "status_done": "COMPLETADO",
        "status_skipped": "OMITIDO (Óptimo)",
        "status_failed": "FALLIDO",
        "footer_lifetime": "Espacio Total Ahorrado por SawIt: {saved} ({count} Archivos)",
        "footer_session": "Esta Sesión: {saved} ({percent}%)",
        "hw_badge": "Hardware: {hw}",
        "overwrite_keyword": "SOBRESCRIBIR",
        "confirm_title": "ADVERTENCIA ESTRICTA: Modo Sobrescribir Originales",
        "confirm_msg": (
            "Has seleccionado el modo SOBRESCRIBIR ORIGINALES.\n\n"
            "• Los archivos originales serán reemplazados permanentemente por la versión comprimida.\n"
            "• SawIt utiliza Reemplazo Atómico y Guardia de Tamaño (el original se conserva si falla o si el resultado es mayor).\n"
            "• Confirma que comprendes este riesgo antes de continuar."
        ),
        "confirm_checkbox": "Entiendo que los archivos originales se sobrescribirán permanentemente.",
        "confirm_input_label": "Escribe \"{keyword}\" abajo para desbloquear el botón de ejecución:",
        "confirm_btn_proceed": "Sí, Sobrescribir e Iniciar",
        "confirm_btn_cancel": "Cancelar",
        "summary_title": "¡Compresión por Lotes Completada!",
        "summary_headline": "¡Listo! Acabas de ahorrar {saved} ({percent}%) en {seconds} segundos.",
        "summary_details": (
            "Total Procesados: {total} | Exitosos: {done} | Omitidos (Ya Óptimos): {skipped} | Fallidos: {failed}\n"
            "Tamaño Original: {orig_size}  ➔  Tamaño Final: {new_size}"
        ),
        "summary_support_pitch": (
            "SawIt es 100% gratuito, sin anuncios y procesa todos tus archivos en privado en tu PC.\n"
            "Si SawIt te ayudó a ahorrar espacio y tiempo, considera apoyar su desarrollo:"
        ),
        "btn_close": "Cerrar",
        "profile_default_public": "Default Public (Copia Segura - Equilibrado)",
        "profile_high_quality": "Alta Calidad (Visual Nítido ~40-60%)",
        "profile_balanced": "Equilibrado Recomendado (Ahorra ~70-80%)",
        "profile_extreme": "Compresión Extrema (Tamaño Mínimo)",
        "profile_production": "Production Overwrite (Video CQ24 + Foto 1-2MB)",
        "grp_video": "Ajustes de Video (FFmpeg + GPU)",
        "grp_photo": "Ajustes de Foto / Imagen",
        "grp_pdf_office": "Ajustes de Documentos PDF y Office",
        "lbl_video_codec": "Códec de Video:",
        "lbl_video_cq": "Calidad CQ / CRF (18=Nítido, 24=Ideal, 30=Pequeño):",
        "lbl_video_res": "Resolución Máxima:",
        "lbl_video_audio": "Modo de Audio:",
        "lbl_photo_mode": "Modo de Compresión de Fotos:",
        "photo_mode_quality": "Porcentaje de Calidad (1-100%)",
        "photo_mode_target": "Rango de Tamaño Objetivo (Min - Max MB)",
        "lbl_photo_quality": "Calidad de Foto (%):",
        "lbl_photo_min_mb": "Objetivo Mín (MB):",
        "lbl_photo_max_mb": "Objetivo Máx (MB):",
        "chk_heic_to_jpg": "Convertir automáticamente .HEIC a .JPG",
        "chk_png_quant": "Cuantización Inteligente PNG (Hasta 70% menor con transparencia)",
        "lbl_pdf_preset": "Preajuste de Compresión PDF:",
        "pdf_high": "Alta Calidad (150 DPI)",
        "pdf_balanced": "Equilibrado (120 DPI - Recomendado)",
        "pdf_extreme": "Compresión Extrema (72 DPI)",
        "lbl_office_quality": "Calidad de Imágenes en Office (%):",
        "msg_no_files": "La cola está vacía. Añade archivos o carpetas primero.",
        "msg_added_files": "Se añadieron {count} archivos a la cola.",
        "empty_queue_title": "No Hay Archivos en la Cola",
        "empty_queue_hint": "Arrastra y suelta archivos o carpetas arriba, o haz clic en 'Añadir Archivos' / 'Añadir Carpeta' para comenzar.",
    },
    "ru": {
        "app_tagline": "Огромные файлы? Saw It! Сжимайте медиа и документы 100% локально на ПК.",
        "drop_title": "Перетащите файлы или папки сюда",
        "drop_subtitle": "Поддержка Видео, Фото, PDF, Office (DOCX/PPTX/XLSX), Аудио и GIF (100% Офлайн)",
        "btn_add_files": "Добавить файлы",
        "btn_add_folder": "Добавить папку",
        "btn_clear_queue": "Очистить очередь",
        "btn_start": "Начать сжатие (Saw It!)",
        "btn_pause": "Пауза",
        "btn_resume": "Продолжить",
        "btn_cancel": "Отмена",
        "btn_support": "Поддержать проект (Ko-fi / Sponsors)",
        "btn_about_support": "О программе и поддержка SawIt",
        "btn_theme_toggle": "Тема",
        "lbl_language": "Язык:",
        "lbl_profile": "Профиль / Пресет:",
        "lbl_output_mode": "Режим сохранения:",
        "mode_safe_copy": "Безопасная копия (Подпапка / Суффикс)",
        "mode_overwrite": "Перезаписать оригиналы (In-Place Atomic Overwrite)",
        "lbl_categories": "Активные категории:",
        "cat_video": "Видео",
        "cat_photo": "Фото / Изображения",
        "cat_pdf": "PDF",
        "cat_office": "Office (Word/PPT/Excel)",
        "cat_audio_gif": "Аудио и GIF",
        "lbl_min_size": "Пропускать файлы меньше (КБ):",
        "chk_skip_compressed": "Пропускать уже сжатые файлы",
        "tab_queue": "Очередь сжатия",
        "tab_settings": "Настройки",
        "tab_logs": "Журнал событий",
        "col_file": "Имя файла",
        "col_category": "Категория",
        "col_orig_size": "Исходный размер",
        "col_new_size": "Новый размер",
        "col_saved": "Сэкономлено",
        "col_status": "Статус",
        "status_pending": "ОЖИДАНИЕ",
        "status_processing": "ОБРАБОТКА...",
        "status_done": "ГОТОВО",
        "status_skipped": "ПРОПУЩЕН (Оптимален)",
        "status_failed": "ОШИБКА",
        "footer_lifetime": "Всего сэкономлено с SawIt: {saved} ({count} файлов)",
        "footer_session": "За сессию: {saved} ({percent}%)",
        "hw_badge": "Ускорение: {hw}",
        "overwrite_keyword": "ПЕРЕЗАПИСАТЬ",
        "confirm_title": "СТРОГОЕ ПРЕДУПРЕЖДЕНИЕ: Перезапись оригиналов",
        "confirm_msg": (
            "Вы выбрали режим ПЕРЕЗАПИСИ ОРИГИНАЛЬНЫХ ФАЙЛОВ.\n\n"
            "• Исходные файлы будут навсегда заменены сжатыми версиями.\n"
            "• SawIt использует атомарную замену и защиту размера (оригинал сохраняется при сбое или если новый файл больше).\n"
            "• Подтвердите, что вы понимаете риск перед началом."
        ),
        "confirm_checkbox": "Я понимаю, что оригинальные файлы будут безвозвратно перезаписаны.",
        "confirm_input_label": "Введите слово \"{keyword}\" ниже для разблокировки кнопки запуска:",
        "confirm_btn_proceed": "Да, перезаписать и начать",
        "confirm_btn_cancel": "Отмена",
        "summary_title": "Пакетное сжатие завершено!",
        "summary_headline": "Готово! Вы только что сэкономили {saved} ({percent}%) за {seconds} сек.",
        "summary_details": (
            "Всего обработано: {total} | Успешно: {done} | Пропущено (оптимально): {skipped} | Ошибок: {failed}\n"
            "Исходный размер: {orig_size}  ➔  Итоговый размер: {new_size}"
        ),
        "summary_support_pitch": (
            "SawIt на 100% бесплатен, без рекламы и обрабатывает файлы локально на вашем ПК.\n"
            "Если SawIt сэкономил вам место на диске и время, поддержите разработку:"
        ),
        "btn_close": "Закрыть",
        "profile_default_public": "Default Public (Безопасная копия - Баланс)",
        "profile_high_quality": "Высокое качество (Четкость ~40-60%)",
        "profile_balanced": "Сбалансированный (Экономия ~70-80%)",
        "profile_extreme": "Максимальное сжатие (Минимальный размер)",
        "profile_production": "Production Overwrite (Видео CQ24 + Фото 1-2МБ)",
        "grp_video": "Настройки видео (FFmpeg + GPU)",
        "grp_photo": "Настройки фото и изображений",
        "grp_pdf_office": "Настройки PDF и документов Office",
        "lbl_video_codec": "Видеокодек:",
        "lbl_video_cq": "Качество CQ / CRF (18=Четко, 24=Идеал, 30=Сжато):",
        "lbl_video_res": "Макс. разрешение:",
        "lbl_video_audio": "Аудио:",
        "lbl_photo_mode": "Режим сжатия фото:",
        "photo_mode_quality": "Процент качества (1-100%)",
        "photo_mode_target": "Целевой диапазон размера (Мин - Макс МБ)",
        "lbl_photo_quality": "Качество фото (%):",
        "lbl_photo_min_mb": "Мин. размер (МБ):",
        "lbl_photo_max_mb": "Макс. размер (МБ):",
        "chk_heic_to_jpg": "Автоконвертация .HEIC в .JPG",
        "chk_png_quant": "Умное квантование PNG (до 70% меньше с прозрачностью)",
        "lbl_pdf_preset": "Пресет сжатия PDF:",
        "pdf_high": "Высокое качество (150 DPI)",
        "pdf_balanced": "Сбалансированный (120 DPI)",
        "pdf_extreme": "Максимальное сжатие (72 DPI)",
        "lbl_office_quality": "Качество изображений в Office (%):",
        "msg_no_files": "Очередь пуста. Сначала добавьте файлы или папки.",
        "msg_added_files": "Добавлено файлов в очередь: {count}.",
        "empty_queue_title": "Очередь сжатия пуста",
        "empty_queue_hint": "Перетащите файлы или папки в область выше или нажмите «Добавить файлы» / «Добавить папку», чтобы начать сжатие.",
    },
    "zh": {
        "app_tagline": "文件体积太大？Saw It！100% 本地私密极速压缩媒体与文档。",
        "drop_title": "将文件或文件夹拖放到此处",
        "drop_subtitle": "支持 视频、照片、PDF、Office 文档 (DOCX/PPTX/XLSX)、音频与 GIF (100% 离线安全)",
        "btn_add_files": "添加文件",
        "btn_add_folder": "添加文件夹",
        "btn_clear_queue": "清空队列",
        "btn_start": "开始压缩 (Saw It!)",
        "btn_pause": "暂停",
        "btn_resume": "继续",
        "btn_cancel": "取消",
        "btn_support": "赞助支持 SawIt (Ko-fi / GitHub)",
        "btn_about_support": "关于与支持 SawIt",
        "btn_theme_toggle": "主题",
        "lbl_language": "语言:",
        "lbl_profile": "预设方案:",
        "lbl_output_mode": "输出模式:",
        "mode_safe_copy": "安全副本 (子文件夹 / 后缀)",
        "mode_overwrite": "覆盖原文件 (In-Place Atomic Overwrite)",
        "lbl_categories": "启用的文件类型:",
        "cat_video": "视频",
        "cat_photo": "照片 / 图片",
        "cat_pdf": "PDF",
        "cat_office": "Office (Word/PPT/Excel)",
        "cat_audio_gif": "音频与 GIF",
        "lbl_min_size": "忽略小于此大小的文件 (KB):",
        "chk_skip_compressed": "跳过已压缩过的文件",
        "tab_queue": "压缩队列",
        "tab_settings": "高级设置",
        "tab_logs": "运行日志",
        "col_file": "文件名",
        "col_category": "类别",
        "col_orig_size": "原始大小",
        "col_new_size": "压缩后大小",
        "col_saved": "已节省",
        "col_status": "状态",
        "status_pending": "等待中",
        "status_processing": "处理中...",
        "status_done": "已完成",
        "status_skipped": "已跳过 (已最优)",
        "status_failed": "失败",
        "footer_lifetime": "SawIt 累计为您节省空间: {saved} ({count} 个文件)",
        "footer_session": "本次会话: {saved} ({percent}%)",
        "hw_badge": "硬件加速: {hw}",
        "overwrite_keyword": "覆盖",
        "confirm_title": "严重警告：原位覆盖模式",
        "confirm_msg": (
            "您选择了【覆盖原文件】模式 (In-Place Overwrite)。\n\n"
            "• 原始文件将被压缩后的版本永久替换。\n"
            "• SawIt 采用原子替换与智能体积保护机制（若压缩失败或压缩后体积变大，原文件将100%保留）。\n"
            "• 请在继续前确认您了解此操作。"
        ),
        "confirm_checkbox": "我已了解原始文件将被永久覆盖。",
        "confirm_input_label": "请在下方输入“{keyword}”以解锁执行按钮：",
        "confirm_btn_proceed": "确认覆盖并开始压缩",
        "confirm_btn_cancel": "取消",
        "summary_title": "批量压缩完成！",
        "summary_headline": "完成！您刚刚在 {seconds} 秒内节省了 {saved} ({percent}%)。",
        "summary_details": (
            "处理总数: {total} | 成功: {done} | 跳过 (已最优): {skipped} | 失败: {failed}\n"
            "原始总大小: {orig_size}  ➔  最终总大小: {new_size}"
        ),
        "summary_support_pitch": (
            "SawIt 100% 免费、无广告，所有文件均在您的电脑本地私密处理。\n"
            "如果 SawIt 帮您节省了宝贵的磁盘空间和时间，欢迎支持我们的持续开发："
        ),
        "btn_close": "关闭",
        "profile_default_public": "Default Public (安全副本 - 均衡推荐)",
        "profile_high_quality": "高品质 (画质优先 ~40-60%)",
        "profile_balanced": "均衡推荐 (节省 ~70-80%)",
        "profile_extreme": "极限压缩 (最小体积)",
        "profile_production": "Production Overwrite (视频 CQ24 + 照片 1-2MB)",
        "grp_video": "视频设置 (FFmpeg + GPU)",
        "grp_photo": "照片 / 图像设置",
        "grp_pdf_office": "PDF 与 Office 文档设置",
        "lbl_video_codec": "视频编码:",
        "lbl_video_cq": "CQ / CRF 画质 (18=极清, 24=理想, 30=小体积):",
        "lbl_video_res": "最大分辨率:",
        "lbl_video_audio": "音频模式:",
        "lbl_photo_mode": "照片压缩模式:",
        "photo_mode_quality": "画质百分比 (1-100%)",
        "photo_mode_target": "目标体积范围 (最小 - 最大 MB)",
        "lbl_photo_quality": "照片画质 (%):",
        "lbl_photo_min_mb": "最小目标 (MB):",
        "lbl_photo_max_mb": "最大目标 (MB):",
        "chk_heic_to_jpg": "自动将 .HEIC 转换为 .JPG",
        "chk_png_quant": "智能 PNG 量化 (保留透明度并减小高达 70% 体积)",
        "lbl_pdf_preset": "PDF 压缩预设:",
        "pdf_high": "高品质 (150 DPI)",
        "pdf_balanced": "均衡 (120 DPI - 推荐)",
        "pdf_extreme": "极限压缩 (72 DPI)",
        "lbl_office_quality": "Office 内部图片质量 (%):",
        "msg_no_files": "队列为空，请先添加文件或文件夹。",
        "msg_added_files": "成功添加 {count} 个文件到队列。",
        "empty_queue_title": "压缩队列为空",
        "empty_queue_hint": "将文件或文件夹拖放到上方区域，或点击“添加文件” / “添加文件夹”开始极速压缩。",
    },
}


def detect_os_language() -> str:
    """
    Auto-detect OS locale using PySide6 QLocale (if available) or Python's locale/env.
    Maps to one of ['id', 'ms', 'en', 'es', 'ru', 'zh'], with 'en' as fallback.
    """
    raw_locale = ""
    try:
        from PySide6.QtCore import QLocale
        raw_locale = QLocale.system().name()
    except Exception:
        pass

    if not raw_locale:
        try:
            loc = locale.getlocale()[0] or ""
            raw_locale = loc
        except Exception:
            raw_locale = os.environ.get("LANG", "en_US")

    norm = raw_locale.lower().replace("-", "_")
    if norm.startswith("id") or "indonesian" in norm:
        return "id"
    if norm.startswith("ms") or "malay" in norm:
        return "ms"
    if norm.startswith("es") or "spanish" in norm:
        return "es"
    if norm.startswith("ru") or "russian" in norm:
        return "ru"
    if norm.startswith("zh") or "chinese" in norm:
        return "zh"
    return "en"


class I18nManager:
    """Manages active language, string lookups, and live language change callbacks."""

    def __init__(self, initial_lang: str = "auto") -> None:
        self._listeners: List[Callable[[str], None]] = []
        if initial_lang == "auto" or initial_lang not in SUPPORTED_LANGUAGES:
            self.current_lang = detect_os_language()
        else:
            self.current_lang = initial_lang

    def set_language(self, lang_code: str) -> None:
        if lang_code == "auto":
            lang_code = detect_os_language()
        if lang_code not in SUPPORTED_LANGUAGES:
            lang_code = "en"
        if lang_code != self.current_lang:
            self.current_lang = lang_code
            for cb in self._listeners:
                try:
                    cb(self.current_lang)
                except Exception:
                    pass

    def on_language_changed(self, callback: Callable[[str], None]) -> None:
        self._listeners.append(callback)

    def t(self, key: str, **kwargs: object) -> str:
        """Translate key in current language with fallback to English."""
        catalog = TRANSLATIONS.get(self.current_lang, TRANSLATIONS["en"])
        text = catalog.get(key) or TRANSLATIONS["en"].get(key, key)
        if kwargs:
            try:
                return text.format(**kwargs)
            except Exception:
                return text
        return text

    def get_overwrite_keyword(self) -> str:
        return OVERWRITE_KEYWORDS.get(self.current_lang, "OVERWRITE")

    def is_valid_overwrite_confirmation(self, user_input: str) -> bool:
        """Accepts the localized overwrite keyword, or universal OVERWRITE / TIMPA."""
        cleaned = user_input.strip().upper()
        expected = self.get_overwrite_keyword().upper()
        return cleaned in {expected, "OVERWRITE", "TIMPA"}
