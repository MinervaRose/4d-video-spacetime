import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { applyRotation, compose, PLANES, projectOrthographic, projectPerspective, rotation, sourceTimeSlice, type Mat4, type Vec4 } from './math4d';
import { parseAsset, FIXTURES, trajectorySegments } from './assets';
import { generateTesseract } from './tesseract';

const reference = JSON.parse(readFileSync(new URL('../../examples/math-parity/reference-cases.json', import.meta.url), 'utf8'));
const close = (actual: number[], expected: number[]) => actual.forEach((v, i) => expect(v).toBeCloseTo(expected[i], 6));
const bytes = (name: string) => readFileSync(new URL(`../public/examples/${name}/scene.4dv`, import.meta.url));
const meta = (name: string) => JSON.parse(readFileSync(new URL(`../public/examples/${name}/scene_metadata.json`, import.meta.url), 'utf8'));
const buffer = (data: Buffer) => Uint8Array.from(data).buffer;

describe('Python analytical parity', () => {
  it('matches all declared matrices, transformed points, and projections', () => {
    expect(reference.coordinate_order).toEqual(['x', 'y', 'z', 't']);
    expect(reference.matrix_layout).toBe('rows; matrix[row][column]');
    expect(reference.vector_convention).toBe('column; transformed = matrix @ input');
    for (const test of reference.cases) {
      const matrix = compose(test.operations.map((op: { rotation: typeof PLANES[number]; theta: number }) => rotation(op.rotation, op.theta)));
      const result = applyRotation(test.input, matrix);
      close(result, test.expected4d);
      if (test.expected_matrix) matrix.forEach((row, i) => close(row, test.expected_matrix[i]));
      if (test.projection) {
        const result3 = test.projection.mode === 'perspective'
          ? projectPerspective([result], test.projection.d4, test.projection.margin, test.projection.epsilon)[0]
          : projectOrthographic([result])[0];
        close(result3, test.expected3d);
      }
    }
  });
  it('supports all planes with identity, inverse, norm, and noncommuting composition', () => {
    const p: Vec4 = [0.3, -0.8, 0.5, 0.7];
    const norm = (v: Vec4) => v.reduce((sum, x) => sum + x * x, 0);
    for (const plane of PLANES) {
      close(applyRotation(p, rotation(plane, 0)), p);
      close(applyRotation(p, rotation(plane, 2 * Math.PI)), p);
      const turned = applyRotation(p, rotation(plane, 0.71));
      expect(norm(turned)).toBeCloseTo(norm(p), 10);
      close(applyRotation(turned, rotation(plane, -0.71)), p);
    }
    const a: Mat4 = compose([rotation('XT', 0.5), rotation('YT', 0.8)]);
    const b: Mat4 = compose([rotation('YT', 0.8), rotation('XT', 0.5)]);
    expect(applyRotation(p, a)[0]).not.toBeCloseTo(applyRotation(p, b)[0], 4);
  });
  it('enforces perspective safety over chamber and scene', () => {
    const { vertices } = generateTesseract();
    const scene: Vec4[] = [[0.2, 0.1, 0.1, 0]];
    const rotated = [...vertices, ...scene].map(p => applyRotation(p, rotation('XT', Math.PI / 4)));
    expect(() => projectPerspective(rotated.slice(16), 1.5)).not.toThrow();
    expect(() => projectPerspective(rotated, 1.5)).toThrow(/margin/);
    expect(() => projectPerspective([[0, 0, 0, 2.9]], 3)).not.toThrow();
    expect(() => projectPerspective([[0, 0, 0, 2.900001]], 3)).toThrow(/margin/);
    expect(() => projectPerspective([[0, 0, 0, 0]], 3, 0)).toThrow();
  });
  it('slices canonical source time inclusively before rotation', () => {
    const points: Vec4[] = [[0, 0, 0, -0.1], [0, 0, 0, 0], [0, 0, 0, 0.1]];
    expect(sourceTimeSlice(points, 0, 0.1)).toEqual([true, true, true]);
    expect(sourceTimeSlice(points, 0, 0)).toEqual([false, true, false]);
    expect(() => sourceTimeSlice(points, 1.2, 0)).toThrow();
  });
});

describe('canonical fixtures and geometry', () => {
  it('connects frame-major multi-track records without bridging missing observations', () => {
    const seed = parseAsset(buffer(bytes('stationary-point')), meta('stationary-point')).samples[0];
    const samples = [
      { ...seed, trackId: 1, frameIndex: 0 },
      { ...seed, trackId: 2, frameIndex: 0 },
      { ...seed, trackId: 1, frameIndex: 1 },
      { ...seed, trackId: 2, frameIndex: 2 },
      { ...seed, trackId: 1, frameIndex: 2 },
    ];
    expect(trajectorySegments(samples)).toEqual([[0, 2], [2, 4]]);
  });
  it('has exactly the canonical tesseract topology', () => {
    const { vertices, edges } = generateTesseract();
    expect(vertices).toHaveLength(16); expect(edges).toHaveLength(32);
    expect(new Set(vertices.map(v => v.join(','))).size).toBe(16);
    for (const [a, b] of edges) expect(vertices[a].filter((v, i) => v !== vertices[b][i])).toHaveLength(1);
  });
  it.each(FIXTURES)('loads %s, with header, stride, flags, count and representative values', name => {
    const raw = bytes(name), metadata = meta(name);
    expect(raw.equals(readFileSync(new URL(`../../examples/synthetic/${name}/scene.4dv`, import.meta.url)))).toBe(true);
    expect(metadata).toEqual(JSON.parse(readFileSync(new URL(`../../examples/synthetic/${name}/scene_metadata.json`, import.meta.url), 'utf8')));
    const view = new DataView(buffer(raw));
    expect(view.getUint32(8, true)).toBe(101);
    expect(view.getUint32(12, true)).toBe(40);
    expect(view.getUint32(16, true)).toBe(127);
    expect(raw.length).toBe(24 + 101 * 40);
    const asset = parseAsset(buffer(raw), metadata);
    expect(asset.samples).toHaveLength(101);
    const x = { 'stationary-point': [0.25, 0.25, 0.25], 'constant-velocity-x': [-0.6, 0, 0.6], 'constant-acceleration-x': [0.025, -0.1, 0.325] }[name];
    [0, 50, 100].forEach((i, j) => {
      expect(asset.samples[i].position[0]).toBeCloseTo(x[j], 6);
      expect(asset.samples[i].position[3]).toBeCloseTo([-1, 0, 1][j], 6);
      expect(asset.samples[i].pointId).toBe(i);
      expect(asset.samples[i].frameIndex).toBe(i);
      expect(asset.samples[i].trackId).toBe(0);
      expect(asset.samples[i].sourceTimeSeconds).toBeCloseTo(i * 0.02, 6);
    });
  });
  it('preserves stationary spatial position and accelerated 4D curvature', () => {
    const stationary = parseAsset(buffer(bytes('stationary-point')), meta('stationary-point')).samples.map(s => s.position);
    const baseline = projectOrthographic(stationary);
    baseline.forEach(p => close(p, baseline[0]));
    const turned = projectOrthographic(stationary.map(p => applyRotation(p, rotation('XT', Math.PI / 4))));
    expect(Math.abs(turned[100][0] - turned[0][0])).toBeGreaterThan(1);
    const accelerated = parseAsset(buffer(bytes('constant-acceleration-x')), meta('constant-acceleration-x')).samples.map(s => s.position);
    const second = (points: Vec4[], i: number) => points[i + 2].map((v, axis) => v - 2 * points[i + 1][axis] + points[i][axis]);
    const rotated = accelerated.map(p => applyRotation(p, rotation('ZT', 0.7)));
    const norm = (v: number[]) => Math.hypot(...v);
    expect(norm(second(accelerated, 40))).toBeGreaterThan(1e-4);
    expect(norm(second(rotated, 40))).toBeCloseTo(norm(second(accelerated, 40)), 6);
  });
  it('rejects malformed headers, lengths, flags, metadata and coordinates', () => {
    const raw = bytes('stationary-point'), metadata = meta('stationary-point');
    const mutate = (offset: number, method: 'setUint8' | 'setUint16' | 'setUint32' | 'setFloat32', value: number) => {
      const copy = buffer(raw); const view = new DataView(copy);
      if (method === 'setUint8') view.setUint8(offset, value);
      else view[method](offset, value, true);
      return copy;
    };
    for (const bad of [mutate(0, 'setUint8', 0), mutate(4, 'setUint16', 2), mutate(6, 'setUint16', 1),
      mutate(8, 'setUint32', 100), mutate(12, 'setUint32', 44), mutate(16, 'setUint32', 255),
      mutate(20, 'setUint32', 1), mutate(24, 'setFloat32', NaN), buffer(raw.subarray(0, 40)),
      buffer(Buffer.concat([raw, Buffer.from([0])]))])
      expect(() => parseAsset(bad, metadata)).toThrow();
    expect(() => parseAsset(buffer(raw), { ...metadata, record_count: 100 })).toThrow(/record_count/);
    expect(() => parseAsset(buffer(raw), { ...metadata, fields: { ...metadata.fields, rgb: false } })).toThrow(/flags/);
  });
});
