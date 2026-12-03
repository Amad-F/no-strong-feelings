import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "No Strong Feelings — Your next tech role, mapped out",
  description: "Upload your CV, pick your dream role, and get a personal step-by-step plan based on what employers want right now.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="antialiased">
        <div className="bg-aurora" />
        {children}
      </body>
    </html>
  );
}
