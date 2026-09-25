import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "KIRA — Evidence-First Autonomous AI Task Agent",
  description: "Plan. Execute. Verify. Deliver. Autonomous AI task execution engine with verifiable evidence traces.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="min-h-screen bg-background text-zinc-100 flex flex-col antialiased">
        {children}
      </body>
    </html>
  );
}
