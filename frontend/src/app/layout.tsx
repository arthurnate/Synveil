import type { Metadata } from "next";
import {
  Space_Grotesk,
  Geist_Mono,
  Sixtyfour,
} from "next/font/google";

import "./globals.css";

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-space",
});

const geistMono = Geist_Mono({
  subsets: ["latin"],
  variable: "--font-geist-mono",
});

const sixtyfour = Sixtyfour({
  subsets: ["latin"],
  variable: "--font-display",
});

export const metadata: Metadata = {
  title: "Synveil — See Beyond Syntax",
  description:
    "Autonomous multi-agent code intelligence and repository auditing.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body
        className={`${spaceGrotesk.variable} ${geistMono.variable} ${sixtyfour.variable} antialiased`}
      >
        {children}
      </body>
    </html>
  );
}