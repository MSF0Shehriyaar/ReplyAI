import type { Metadata, Viewport } from "next";
import "./globals.css";
import "../../shared/product-theme.css";

export const metadata: Metadata = {
  title: "Ishvika Automation · Control Room",
  description: "Your private workspace for Instagram conversations, personality, and reply controls.",
  icons: {
    icon: "/favicon.svg",
    shortcut: "/favicon.svg",
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
  themeColor: "#191a26",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}
