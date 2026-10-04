import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parseAsset, type Asset } from './assets';
import { nearestFrameTime, sourceReferenceTiming, sourceTimeFromTau } from './source-reference';

const root = new URL('../../examples/real/grundig/', import.meta.url);
const webm = new URL('source.webm', root);
const raw = readFileSync(new URL('../../viewer/public/examples/grundig/scene.4dv', import.meta.url));
const metadata = JSON.parse(readFileSync(new URL('../../viewer/public/examples/grundig/scene_metadata.json', import.meta.url), 'utf8'));
const asset = parseAsset(Uint8Array.from(raw).buffer, metadata);
const timing = sourceReferenceTiming(asset);
const clone = (): Asset => ({ ...asset, samples: asset.samples.map(sample => ({ ...sample })), metadata: structuredClone(metadata) });

describe('Grundig source reference', () => {
  it('keeps the canonical reviewed WebM bytes', () => {
    expect(createHash('sha256').update(readFileSync(webm)).digest('hex'))
      .toBe('eeed18c4fc74520b7b54759edccfa340743b27aff49660895416d1f5b12ad64a');
  });
  it('derives ordered decoded timestamps from the asset records', () => {
    expect(timing.frames).toHaveLength(71);
    expect(timing.range).toEqual({ sourceMin: 0.042, sourceMax: 2.961, targetMin: -1, targetMax: 1 });
    expect(timing.frames[0]).toBeCloseTo(0.042, 5);
    expect(timing.frames.at(-1)).toBeCloseTo(2.961, 5);
    expect(timing.frames.every((time, i) => i === 0 || time > timing.frames[i - 1])).toBe(true);
  });
  it.each([[-1, 0.042], [-0.5, 0.77175], [0, 1.5015], [0.5, 2.23125], [1, 2.961]])
  ('inverts normalized tau %s to continuous source time %s', (tau, seconds) => {
    expect(sourceTimeFromTau(tau, timing.range)).toBeCloseTo(seconds, 8);
  });
  it('selects endpoint and representative interior decoded frames', () => {
    expect(nearestFrameTime(timing.frames, sourceTimeFromTau(-1, timing.range))).toBe(timing.frames[0]);
    expect(nearestFrameTime(timing.frames, sourceTimeFromTau(1, timing.range))).toBe(timing.frames.at(-1));
    for (const tau of [-0.72, -0.1, 0.37, 0.8]) {
      const target = sourceTimeFromTau(tau, timing.range);
      const selected = nearestFrameTime(timing.frames, target);
      expect(selected).toBe(timing.frames.reduce((best, frame) =>
        Math.abs(frame - target) < Math.abs(best - target) ? frame : best));
    }
  });
  it('chooses the earlier decoded frame on an exact tie', () => {
    expect(nearestFrameTime([0.042, 0.084, 0.126], 0.105)).toBe(0.084);
    expect(nearestFrameTime([0.042, 0.084, 0.126], 0.084)).toBe(0.084);
  });
  it('rejects absent or inconsistent timing and frame records', () => {
    const missingField = clone();
    (missingField.metadata.fields as Record<string, unknown>).source_time_seconds = false;
    expect(() => sourceReferenceTiming(missingField)).toThrow(/requires/);
    const missingRange = clone();
    delete (missingRange.metadata.normalization as Record<string, Record<string, unknown>>).time.source_min_seconds;
    expect(() => sourceReferenceTiming(missingRange)).toThrow(/normalization/);
    const absent = clone(); absent.samples = [];
    expect(() => sourceReferenceTiming(absent)).toThrow(/no frame/);
    const inconsistent = clone();
    inconsistent.samples[1].frameIndex = inconsistent.samples[0].frameIndex;
    inconsistent.samples[1].sourceTimeSeconds = inconsistent.samples[0].sourceTimeSeconds + 0.1;
    expect(() => sourceReferenceTiming(inconsistent)).toThrow(/Inconsistent/);
    const missingFrame = clone(); missingFrame.samples = missingFrame.samples.filter(s => s.frameIndex !== 1);
    expect(() => sourceReferenceTiming(missingFrame)).toThrow(/consecutive/);
    const unordered = clone(); unordered.samples = unordered.samples.map(s => ({ ...s, sourceTimeSeconds: -s.sourceTimeSeconds }));
    expect(() => sourceReferenceTiming(unordered)).toThrow(/increasing/);
    const mismatchedRange = clone();
    (mismatchedRange.metadata.normalization as Record<string, Record<string, unknown>>).time.source_max_seconds = 3.003;
    expect(() => sourceReferenceTiming(mismatchedRange)).toThrow(/endpoints/);
    expect(() => sourceTimeFromTau(1.01, timing.range)).toThrow(/outside/);
  });
});
