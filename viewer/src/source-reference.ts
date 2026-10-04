import type { Asset } from './assets';

export interface SourceTimeRange {
  sourceMin: number;
  sourceMax: number;
  targetMin: number;
  targetMax: number;
}

const object = (value: unknown): Record<string, unknown> => {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('Missing source timing metadata');
  return value as Record<string, unknown>;
};

/** Use decoded frame records, with metadata only to validate the documented range. */
export function sourceReferenceTiming(asset: Asset): { frames: number[]; range: SourceTimeRange } {
  const fields = object(asset.metadata.fields);
  if (fields.frame_index !== true || fields.source_time_seconds !== true)
    throw new Error('Source reference requires frame index and source time fields');
  const time = object(object(asset.metadata.normalization).time);
  const range = {
    sourceMin: time.source_min_seconds,
    sourceMax: time.source_max_seconds,
    targetMin: time.target_min,
    targetMax: time.target_max,
  } as SourceTimeRange;
  if (!Object.values(range).every(value => typeof value === 'number' && Number.isFinite(value)) ||
    range.sourceMin >= range.sourceMax || range.targetMin !== -1 || range.targetMax !== 1)
    throw new Error('Invalid source time normalization');
  if (!asset.samples.length) throw new Error('Source reference has no frame records');
  const byFrame = new Map<number, number>();
  for (const sample of asset.samples) {
    const { frameIndex, sourceTimeSeconds } = sample;
    if (!Number.isSafeInteger(frameIndex) || frameIndex < 0 || !Number.isFinite(sourceTimeSeconds))
      throw new Error('Invalid decoded frame record');
    const previous = byFrame.get(frameIndex);
    if (previous !== undefined && previous !== sourceTimeSeconds)
      throw new Error(`Inconsistent source time for frame ${frameIndex}`);
    byFrame.set(frameIndex, sourceTimeSeconds);
  }
  const ordered = [...byFrame].sort(([a], [b]) => a - b);
  if (ordered[0][0] !== 0 || ordered.some(([index], i) => index !== i))
    throw new Error('Decoded frame indices are not consecutive from zero');
  const frames = ordered.map(([, seconds]) => seconds);
  if (frames.length < 2 || frames.some((seconds, i) => i > 0 && seconds <= frames[i - 1]))
    throw new Error('Decoded frame times are not strictly increasing');
  // Source times in the binary records are float32; metadata stores decimal values.
  if (Math.abs(frames[0] - range.sourceMin) > 1e-5 ||
    Math.abs(frames[frames.length - 1] - range.sourceMax) > 1e-5)
    throw new Error('Decoded frame endpoints disagree with source time normalization');
  return { frames, range };
}

export function sourceTimeFromTau(tau: number, range: SourceTimeRange): number {
  if (!Number.isFinite(tau) || tau < range.targetMin || tau > range.targetMax)
    throw new Error('Tau is outside the normalized source time range');
  return range.sourceMin + (tau - range.targetMin) *
    (range.sourceMax - range.sourceMin) / (range.targetMax - range.targetMin);
}

/** Sorted timestamps; <= makes an exact midpoint choose the earlier frame. */
export function nearestFrameTime(frames: readonly number[], target: number): number {
  if (!frames.length || !Number.isFinite(target)) throw new Error('Invalid nearest-frame request');
  let low = 0, high = frames.length - 1;
  while (low < high) {
    const mid = Math.floor((low + high) / 2);
    if (frames[mid] < target) low = mid + 1;
    else high = mid;
  }
  if (low === 0) return frames[0];
  return target - frames[low - 1] <= frames[low] - target ? frames[low - 1] : frames[low];
}
