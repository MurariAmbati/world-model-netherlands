import { HeroScrollDemo } from "@/components/sections/hero-scroll";
import { BentoDemo } from "@/components/sections/feature-grid";
import { BoxesFooter } from "@/components/layout/footer";
import { Navbar } from "@/components/layout/navbar";
import { Faq5 } from "@/components/sections/faq";
import { Feature } from "@/components/sections/feature-carousel";

export default function Home() {
  return (
    <main className="min-h-screen bg-white dark:bg-black">
      {/* Navigation */}
      <Navbar />

      {/* Hero Section with Scroll Animation */}
      <section className="pt-16">
        <HeroScrollDemo />
      </section>

      {/* Introduction Section */}
      <section id="about" className="bg-white dark:bg-black">
        <Feature />
      </section>

      {/* Features Section */}
      <section id="features" className="py-24 px-4 bg-gray-50 dark:bg-zinc-900">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl md:text-5xl font-bold text-center mb-4">
            Our Features
          </h2>
          <p className="text-gray-600 dark:text-gray-400 text-center max-w-2xl mx-auto mb-16">
            A unified platform for understanding and planning climate adaptation strategies across the Netherlands
          </p>
          <BentoDemo />
        </div>
      </section>

      {/* FAQ Section */}
      <section id="faq" className="bg-white dark:bg-black">
        <Faq5
          badge="FAQ"
          heading="Frequently Asked Questions"
          description="Everything you need to know about Kingdom and how it can help with climate adaptation planning."
        />
      </section>

      {/* Footer */}
      <BoxesFooter />
    </main>
  );
}
