/**
 * CropIcon — renders a small inline SVG symbol for a crop.
 * Phase 13C: visual identity only, does not affect scientific logic.
 */
import { getCropIdentity } from "../../data/cropIdentity";

interface Props {
  crop: string;
  size?: number;
  strokeWidth?: number;
  className?: string;
  style?: React.CSSProperties;
}

export function CropIcon({ crop, size = 24, strokeWidth = 1.8, className, style }: Props) {
  const id = getCropIdentity(crop);
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke={id.color}
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      style={style}
      aria-hidden="true"
    >
      <path d={id.svgPath} />
    </svg>
  );
}
