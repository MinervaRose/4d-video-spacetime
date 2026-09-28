import type { Vec4 } from './math4d';

export function generateTesseract(): { vertices: Vec4[]; edges: [number, number][] } {
  const values = [-1, 1];
  const vertices: Vec4[] = [];
  for (const x of values) for (const y of values) for (const z of values) for (const t of values)
    vertices.push([x, y, z, t]);
  const edges: [number, number][] = [];
  for (let i = 0; i < vertices.length; i++) for (let j = i + 1; j < vertices.length; j++)
    if (vertices[i].filter((v, axis) => v !== vertices[j][axis]).length === 1) edges.push([i, j]);
  return { vertices, edges };
}
