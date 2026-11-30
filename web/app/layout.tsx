import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "SawIt Studio v2.0 — All-in-One Private Media & Document Compressor + Converter",
  description: "100% Local & Private Media, PDF, and Office Compressor & Universal Converter Studio",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="font-sans antialiased selection:bg-emerald-500/30 selection:text-emerald-200">
        {children}
      </body>
    </html>
  );
}
