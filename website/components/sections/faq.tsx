import { Badge } from "@/components/ui/badge";

export interface FaqItem {
  question: string;
  answer: string;
}

export interface Faq5Props {
  badge?: string;
  heading?: string;
  description?: string;
  faqs?: FaqItem[];
}

const defaultFaqs: FaqItem[] = [
  {
    question: "What is Kingdom?",
    answer:
      "Kingdom is an integrated systems model for the Netherlands that combines climate projections, land use, water management, energy, transport, and built environment data to support evidence-based policy decisions for climate adaptation and sustainable development.",
  },
  {
    question: "What climate scenarios does Kingdom use?",
    answer:
      "Kingdom integrates the official KNMI'23 climate scenarios, which project temperature, precipitation, and sea-level changes for the Netherlands through 2100. These scenarios range from moderate (GL) to high-impact (WH) warming pathways.",
  },
  {
    question: "How can Kingdom help with policy decisions?",
    answer:
      "Kingdom enables policymakers to simulate different intervention scenarios—such as dike reinforcement, land-use changes, or energy transitions—and see their projected impacts across interconnected systems like water, agriculture, and urban development.",
  },
  {
    question: "What modules are available in Kingdom?",
    answer:
      "Kingdom includes six core modules: Climate & Atmosphere, Water & Delta Management, Energy Systems, Land Use & Ecosystems, Transport Networks, and Built Environment. Each module can be analyzed independently or as part of integrated scenarios.",
  },
  {
    question: "Is Kingdom based on real data?",
    answer:
      "Yes, Kingdom is built on authoritative Dutch datasets including KNMI climate observations, CBS statistics, Rijkswaterstaat water data, PDOK geographic information, and official government projections. All data sources are documented and regularly updated.",
  },
  {
    question: "Who can use Kingdom?",
    answer:
      "Kingdom is designed for researchers, policymakers, urban planners, and sustainability professionals. The platform offers both technical APIs for advanced users and an intuitive dashboard for exploratory analysis.",
  },
];

export const Faq5 = ({
  badge = "FAQ",
  heading = "Common Questions & Answers",
  description = "Find out all the essential details about our platform and how it can serve your needs.",
  faqs = defaultFaqs,
}: Faq5Props) => {
  return (
    <section className="py-32">
      <div className="container mx-auto px-4">
        <div className="text-center">
          <Badge className="text-xs font-medium">{badge}</Badge>
          <h1 className="mt-4 text-4xl font-semibold">{heading}</h1>
          <p className="mt-6 font-medium text-muted-foreground">
            {description}
          </p>
        </div>
        <div className="mx-auto mt-14 max-w-screen-sm">
          {faqs.map((faq, index) => (
            <div key={index} className="mb-8 flex gap-4">
              <span className="flex size-6 shrink-0 items-center justify-center rounded-sm bg-secondary font-mono text-xs text-primary">
                {index + 1}
              </span>
              <div>
                <div className="mb-2 flex items-center justify-between">
                  <h3 className="font-medium">{faq.question}</h3>
                </div>
                <p className="text-sm text-muted-foreground">{faq.answer}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};
