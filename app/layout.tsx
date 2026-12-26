import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "StyleOS — Your personal wardrobe intelligence",
  description: "A journey-aware personal styling studio built around your real wardrobe.",
  applicationName: "StyleOS"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}