import type { WordSummary } from "../types";
import { Badge } from "./ui";

export function WordCard({ word }: { word: WordSummary }) {
  return (
    <div className="min-w-0">
      <h1 className="studio-word" lang="en">
        {word.word.charAt(0).toUpperCase() + word.word.slice(1)}
      </h1>
      <p className="ipa mt-3 text-2xl text-[#cad4c5]" aria-label={`Pronunciation: ${word.ipa}`}>
        {word.ipa}
      </p>
      <div className="mt-4 flex flex-wrap gap-2">
        <Badge tone="brand">{word.syllables} syllable{word.syllables === 1 ? "" : "s"}</Badge>
        <Badge>{word.difficulty}</Badge>
        {word.target_sounds.length > 0 && (
          <Badge>
            Focus:&nbsp;<span className="ipa">{word.target_sounds.map((s) => `/${s}/`).join(" ")}</span>
          </Badge>
        )}
      </div>
    </div>
  );
}
