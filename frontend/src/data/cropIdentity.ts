/**
 * Crop Visual Identity System — Phase 13C
 * Visual metadata ONLY — does not affect scientific calculations.
 */

export interface CropIdentity {
  key: string;
  label: string;
  /** Accent color (crop-specific hue) */
  color: string;
  /** Muted background tint */
  colorMuted: string;
  /** Border/subtle tint */
  colorSubtle: string;
  /** Inline SVG path for a small crop icon */
  svgPath: string;
  /** Short ecological note (display only) */
  note: string;
}

const CROP_IDENTITY: Record<string, CropIdentity> = {
  maize: {
    key: "maize",
    label: "Maize",
    color: "#d4920a",
    colorMuted: "#fff8e6",
    colorSubtle: "#fde68a",
    svgPath: `M12 2 L12 22 M8 6 Q6 9 8 12 Q10 15 12 12 M16 8 Q18 11 16 14 Q14 17 12 14`,
    note: "Annual cereal · warm-season",
  },
  groundnut: {
    key: "groundnut",
    label: "Groundnut",
    color: "#92400e",
    colorMuted: "#fdf5ec",
    colorSubtle: "#fcd9b0",
    svgPath: `M12 20 Q8 16 8 12 Q8 6 12 4 Q16 6 16 12 Q16 16 12 20 M10 14 L14 14 M10 11 L14 11`,
    note: "Annual legume · nitrogen-fixing",
  },
  cotton: {
    key: "cotton",
    label: "Cotton",
    color: "#4b7eb8",
    colorMuted: "#eff6ff",
    colorSubtle: "#bfdbfe",
    svgPath: `M12 20 Q8 16 9 12 M12 20 Q16 16 15 12 M9 12 Q10 6 12 4 Q14 6 15 12 M9 12 Q10 14 12 15 Q14 14 15 12`,
    note: "Annual fibre crop · Kharif season",
  },
  sorghum: {
    key: "sorghum",
    label: "Sorghum",
    color: "#b45309",
    colorMuted: "#fff7ed",
    colorSubtle: "#fed7aa",
    svgPath: `M12 22 L12 4 M10 4 Q12 2 14 4 M9 7 L15 7 M10 5 L14 5 M8 9 L16 9`,
    note: "Annual cereal · drought-tolerant",
  },
  rice: {
    key: "rice",
    label: "Rice",
    color: "#166534",
    colorMuted: "#f0fdf4",
    colorSubtle: "#bbf7d0",
    svgPath: `M12 22 L12 8 M12 8 Q10 5 8 6 M12 8 Q14 5 16 6 M12 12 Q9 10 8 12 M12 12 Q15 10 16 12 M12 16 Q10 14 9 16 M12 16 Q14 14 15 16`,
    note: "Annual cereal · paddy cultivation",
  },
  coconut: {
    key: "coconut",
    label: "Coconut",
    color: "#065f46",
    colorMuted: "#ecfdf5",
    colorSubtle: "#a7f3d0",
    svgPath: `M12 22 L12 8 M12 8 Q8 6 6 8 Q7 12 10 12 M12 8 Q16 6 18 8 Q17 12 14 12 M12 8 Q10 4 12 2 Q14 4 12 8`,
    note: "Perennial palm · year-round",
  },
};

export function getCropIdentity(cropName: string): CropIdentity {
  const key = cropName?.toLowerCase().trim();
  return CROP_IDENTITY[key] ?? {
    key: key,
    label: cropName,
    color: "#2d9a5f",
    colorMuted: "#e8f7ef",
    colorSubtle: "#d1f0df",
    svgPath: `M12 22 L12 6 M8 10 Q12 6 16 10`,
    note: "Annual crop",
  };
}

export { CROP_IDENTITY };
