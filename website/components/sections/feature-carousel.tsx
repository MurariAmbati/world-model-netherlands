"use client"

import { Badge } from "@/components/ui/badge";
import {
  Carousel,
  CarouselContent,
  CarouselItem,
  CarouselNext,
  CarouselPrevious,
} from "@/components/ui/carousel";
import Image from "next/image";

const slides = [
  {
    title: "Climate Projections",
    description: "KNMI'23 scenario visualization",
    image: "https://images.unsplash.com/photo-1534088568595-a066f410bcda?w=800&h=450&fit=crop",
  },
  {
    title: "Water Management",
    description: "Delta and flood risk modeling",
    image: "https://images.unsplash.com/photo-1468078809804-4c7b3e60a478?w=800&h=450&fit=crop",
  },
  {
    title: "Energy Systems",
    description: "Renewable transition pathways",
    image: "https://images.unsplash.com/photo-1466611653911-95081537e5b7?w=800&h=450&fit=crop",
  },
  {
    title: "Land Use Analysis",
    description: "Ecosystem and agriculture modeling",
    image: "https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=800&h=450&fit=crop",
  },
  {
    title: "Transport Networks",
    description: "Infrastructure resilience planning",
    image: "https://images.unsplash.com/photo-1544620347-c4fd4a3d5957?w=800&h=450&fit=crop",
  },
];

function Feature() {
  return (
    <div className="w-full py-20 lg:py-32">
      <div className="container mx-auto px-4">
        <div className="grid grid-cols-1 lg:grid-cols-2 justify-end items-center gap-10">
          <div className="flex gap-4 flex-col items-start">
            <div>
              <Badge className="text-xs font-medium">Introducing Kingdom</Badge>
            </div>
            <div className="flex gap-2 flex-col">
              <h2 className="text-xl md:text-3xl lg:text-5xl tracking-tighter lg:max-w-xl font-regular text-left">
                Integrated Climate Modeling for the Netherlands
              </h2>
              <p className="text-base max-w-xl lg:max-w-lg leading-relaxed tracking-tight text-muted-foreground text-left">
                Kingdom is a comprehensive systems model that connects climate science,
                water management, energy, land use, and infrastructure planning.
                Built on authoritative Dutch datasets and KNMI&apos;23 climate scenarios,
                we help policymakers and researchers understand how climate change
                will impact interconnected systems and what can be done about it.
              </p>
            </div>
          </div>
          <div className="w-full max-w-full px-12">
            <Carousel className="w-full">
              <CarouselContent>
                {slides.map((slide, index) => (
                  <CarouselItem key={index}>
                    <div className="relative flex rounded-xl aspect-video bg-muted items-center justify-center overflow-hidden">
                      <Image
                        src={slide.image}
                        alt={slide.title}
                        fill
                        className="object-cover"
                      />
                      <div className="absolute inset-0 bg-gradient-to-t from-black/70 to-transparent" />
                      <div className="absolute bottom-4 left-4 text-white">
                        <h3 className="font-semibold text-lg">{slide.title}</h3>
                        <p className="text-sm text-white/80">{slide.description}</p>
                      </div>
                    </div>
                  </CarouselItem>
                ))}
              </CarouselContent>
              <CarouselPrevious />
              <CarouselNext />
            </Carousel>
          </div>
        </div>
      </div>
    </div>
  );
}

export { Feature };
