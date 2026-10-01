import type { Vec4 } from './math4d';

export const FIXTURES = ['stationary-point', 'constant-velocity-x', 'constant-acceleration-x'] as const;
export type FixtureName = typeof FIXTURES[number];
export const SCENES = [...FIXTURES, 'metronome'] as const;
export type SceneName = typeof SCENES[number];
const FIELD_FLAGS = ['point_id', 'track_id', 'rgb', 'alpha', 'confidence', 'frame_index', 'source_time_seconds'] as const;
const HEADER_SIZE = 24;
const STRIDE = 40;

export interface Sample {
  position: Vec4;
  pointId: number;
  trackId: number;
  r: number; g: number; b: number; a: number;
  confidence: number;
  frameIndex: number;
  sourceTimeSeconds: number;
}
export interface Asset {
  samples: Sample[];
  metadata: Record<string, unknown>;
  flags: number;
}

/** Join observations by stable track identity, regardless of asset record order. */
export function trajectorySegments(samples: Sample[]): [number, number][] {
  const byTrack = new Map<number, number[]>();
  samples.forEach((sample, index) => {
    if (sample.trackId < 0) return;
    const indices = byTrack.get(sample.trackId) ?? [];
    indices.push(index);
    byTrack.set(sample.trackId, indices);
  });
  const segments: [number, number][] = [];
  for (const indices of byTrack.values()) {
    indices.sort((a, b) => samples[a].frameIndex - samples[b].frameIndex);
    for (let i = 1; i < indices.length; i++) {
      const previous = indices[i - 1], current = indices[i];
      if (samples[current].frameIndex === samples[previous].frameIndex + 1)
        segments.push([previous, current]);
    }
  }
  return segments;
}

function object(value: unknown, label: string): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error(`Invalid ${label}`);
  return value as Record<string, unknown>;
}

export function parseAsset(buffer: ArrayBuffer, metadataInput: unknown): Asset {
  const view = new DataView(buffer);
  if (buffer.byteLength < HEADER_SIZE) throw new Error('Truncated 24-byte header');
  if ([0, 1, 2, 3].map(i => view.getUint8(i)).some((v, i) => v !== [52, 68, 86, 83][i]))
    throw new Error('Invalid 4DVS magic');
  const major = view.getUint16(4, true), minor = view.getUint16(6, true);
  if (major !== 1 || minor !== 0) throw new Error('Unsupported asset version');
  const count = view.getUint32(8, true), stride = view.getUint32(12, true);
  const flags = view.getUint32(16, true), reserved = view.getUint32(20, true);
  if (stride !== STRIDE) throw new Error('Invalid record stride: expected 40 bytes');
  if (reserved !== 0 || (flags & ~127) !== 0) throw new Error('Reserved header field or unused flag bits');
  if (buffer.byteLength !== HEADER_SIZE + count * stride)
    throw new Error('File length does not match record_count');

  const metadata = object(metadataInput, 'metadata');
  const required = ['asset_spec_version', 'scene_id', 'record_count', 'coordinate_order',
    'coordinate_system', 'normalization', 'source', 'provenance', 'fields', 'created_utc'];
  if (required.some(key => !(key in metadata))) throw new Error('Missing required metadata keys');
  if (metadata.asset_spec_version !== '1.0') throw new Error('Unsupported metadata version');
  if (!Number.isInteger(metadata.record_count) || metadata.record_count !== count)
    throw new Error('Metadata record_count does not match binary records');
  if (JSON.stringify(metadata.coordinate_order) !== '["x","y","z","t"]')
    throw new Error('Invalid coordinate_order');
  const coordinateSystem = object(metadata.coordinate_system, 'coordinate_system');
  const expectedSystem = { spatial_handedness: 'right-handed', x: 'right', y: 'up',
    z: 'toward_viewer_before_3d_camera', t: 'increasing_source_time' };
  if (Object.entries(expectedSystem).some(([key, value]) => coordinateSystem[key] !== value) ||
    Object.keys(coordinateSystem).length !== 5) throw new Error('Invalid coordinate_system');
  for (const key of ['normalization', 'source', 'provenance', 'fields']) object(metadata[key], key);
  for (const key of ['scene_id', 'created_utc'])
    if (typeof metadata[key] !== 'string' || !metadata[key]) throw new Error(`Invalid ${key}`);
  const fields = object(metadata.fields, 'fields');
  let expectedFlags = 0;
  FIELD_FLAGS.forEach((key, bit) => {
    if (typeof fields[key] !== 'boolean') throw new Error('Optional field declarations must be booleans');
    if (fields[key]) expectedFlags |= 1 << bit;
  });
  if (flags !== expectedFlags) throw new Error('Header flags disagree with metadata fields');
  if (object(metadata.source, 'source').type === 'synthetic') {
    const truth = object(metadata.ground_truth, 'ground_truth');
    if (!['trajectory_type', 'equations', 'parameters'].every(key => key in truth))
      throw new Error('Synthetic metadata requires ground_truth');
  }
  const time = object(object(metadata.normalization, 'normalization').time, 'time normalization');
  const lower = time.target_min ?? -1, upper = time.target_max ?? 1;
  if (typeof lower !== 'number' || typeof upper !== 'number' || !Number.isFinite(lower) ||
    !Number.isFinite(upper) || lower > upper) throw new Error('Invalid documented time range');

  const samples: Sample[] = [];
  for (let i = 0; i < count; i++) {
    const o = HEADER_SIZE + i * STRIDE;
    const position: Vec4 = [0, 4, 8, 12].map(offset => view.getFloat32(o + offset, true)) as Vec4;
    const confidence = view.getFloat32(o + 28, true);
    const sourceTimeSeconds = view.getFloat32(o + 36, true);
    if (!position.every(Number.isFinite) || position[3] < lower - 1e-6 || position[3] > upper + 1e-6)
      throw new Error(`Record ${i}: invalid required coordinates or time range`);
    if ((fields.confidence && Number.isNaN(confidence)) ||
      (fields.source_time_seconds && Number.isNaN(sourceTimeSeconds)) ||
      confidence === Infinity || confidence === -Infinity ||
      sourceTimeSeconds === Infinity || sourceTimeSeconds === -Infinity)
      throw new Error(`Record ${i}: invalid optional float`);
    samples.push({ position, pointId: view.getUint32(o + 16, true), trackId: view.getInt32(o + 20, true),
      r: view.getUint8(o + 24), g: view.getUint8(o + 25), b: view.getUint8(o + 26),
      a: view.getUint8(o + 27), confidence, frameIndex: view.getUint32(o + 32, true),
      sourceTimeSeconds });
  }
  return { samples, metadata, flags };
}

export async function loadScene(name: SceneName): Promise<Asset> {
  const base = `${import.meta.env.BASE_URL}examples/${name}`;
  const [binary, meta] = await Promise.all([fetch(`${base}/scene.4dv`), fetch(`${base}/scene_metadata.json`)]);
  if (!binary.ok || !meta.ok) throw new Error(`Failed to load scene ${name}`);
  return parseAsset(await binary.arrayBuffer(), await meta.json());
}

export const loadFixture = (name: FixtureName): Promise<Asset> => loadScene(name);
