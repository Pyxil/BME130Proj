import type { ReactNode } from "react";
import owl from "../assets/owl.svg";
import rabbit from "../assets/rabbit.svg";

type WoodlandHeadingProps = {
  title: ReactNode;
  description?: ReactNode;
  companion?: "rabbit" | "owl";
};

export function WoodlandHeading({ title, description, companion = "owl" }: WoodlandHeadingProps) {
  return (
    <header className="flex items-center justify-between gap-3 rounded-2xl bg-[#25372f] px-5 py-6 text-[#fff8eb] sm:gap-6 sm:px-8 sm:py-8">
      <div className="min-w-0">
        <h1 className="studio-heading break-words">{title}</h1>
        {description && <p className="mt-2 max-w-prose text-base text-[#e1e8d5]">{description}</p>}
      </div>
      <img src={companion === "rabbit" ? rabbit : owl} alt="" width="104" height="104"
        className="size-14 shrink-0 sm:size-24" />
    </header>
  );
}
