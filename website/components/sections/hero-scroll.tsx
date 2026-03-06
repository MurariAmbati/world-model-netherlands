"use client";
import React from "react";
import { ContainerScroll } from "@/components/ui/container-scroll-animation";
import Image from "next/image";

export function HeroScrollDemo() {
  return (
    <div className="flex flex-col overflow-hidden">
      <ContainerScroll
        titleComponent={
          <>
            <h1 className="text-4xl md:text-[6rem] font-bold mt-1 leading-none text-black dark:text-white" style={{ fontFamily: "'PP Editorial New', serif" }}>
              Kingdom
            </h1>
            <p className="text-lg md:text-xl text-gray-600 dark:text-gray-300 mt-4 max-w-2xl mx-auto">
              Integrated systems modeling for climate adaptation, land use, water management, and sustainable policy in the Netherlands
            </p>
          </>
        }
      >
        <Image
          src="/website.png"
          alt="Kingdom Dashboard"
          height={720}
          width={1400}
          className="mx-auto rounded-2xl object-cover h-full object-left-top"
          draggable={false}
        />
      </ContainerScroll>
    </div>
  );
}
