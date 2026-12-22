import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "JATAYU | Follow your curiosity. Discover what comes next.",
  description:
    "An intelligent research discovery platform that helps researchers explore academic literature, connect scientific ideas, identify research gaps, and discover promising research opportunities.",
  icons: {
    icon: "/favicon.ico",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=DM+Sans:ital,wght@0,400;0,500;0,700;1,400&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=JetBrains+Mono:wght@400;500;600&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="bg-cream text-ink antialiased min-h-screen selection:bg-orchid selection:text-ink">
        {children}
      </body>
    </html>
  );
}
