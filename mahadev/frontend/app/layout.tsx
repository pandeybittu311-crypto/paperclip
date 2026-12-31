import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MAHADEV AI TECHNOLOGIES - Agency OS",
  description:
    "AI Automation Agency operating system for local businesses: AI workforce, workflow automation, CRM, approvals and client delivery.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
