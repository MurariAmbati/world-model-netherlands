"use client";
import React from "react";
import { Boxes } from "@/components/ui/background-boxes";
import { cn } from "@/lib/utils";
import { Globe } from "lucide-react";

export function BoxesFooter() {
  return (
    <footer className="h-96 relative w-full overflow-hidden bg-slate-900 flex flex-col items-center justify-center">
      <div className="absolute inset-0 w-full h-full bg-slate-900 z-20 [mask-image:radial-gradient(transparent,white)] pointer-events-none" />

      <Boxes />
      <div className="relative z-20 text-center">
        <div className="flex items-center justify-center space-x-2 mb-4">
          <Globe className="h-8 w-8 text-blue-400" />
          <h2 className={cn("md:text-3xl text-xl text-white font-bold")}>
            Kingdom
          </h2>
        </div>
        <p className="text-neutral-300 mb-6 max-w-md mx-auto">
          Open source climate modeling platform for integrated systems analysis
        </p>
        <div className="flex items-center justify-center gap-6 text-sm text-neutral-400">
          <a href="#" className="hover:text-white transition-colors">Documentation</a>
          <a href="#" className="hover:text-white transition-colors">GitHub</a>
          <a href="#" className="hover:text-white transition-colors">Dashboard</a>
        </div>
        <p className="text-neutral-500 text-sm mt-8">
          MIT License • Built for climate adaptation research
        </p>
      </div>
    </footer>
  );
}
