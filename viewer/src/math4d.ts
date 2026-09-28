/** Canonical [x,y,z,t] column-vector mathematics. Matrices are matrix[row][column]. */
export type Vec4 = [number, number, number, number];
export type Vec3 = [number, number, number];
export type Mat4 = [Vec4, Vec4, Vec4, Vec4];
export const PLANES = ['XY', 'XZ', 'YZ', 'XT', 'YT', 'ZT'] as const;
export type Plane = typeof PLANES[number];
export const ROTATION_ORDER = PLANES;

export function identity(): Mat4 {
  return [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]];
}

export function rotation(plane: Plane, theta: number): Mat4 {
  if (!Number.isFinite(theta)) throw new Error('theta must be finite radians');
  const axes: Record<Plane, [number, number]> = {
    XY: [0, 1], XZ: [0, 2], YZ: [1, 2], XT: [0, 3], YT: [1, 3], ZT: [2, 3],
  };
  const [a, b] = axes[plane];
  if (a === undefined || b === undefined) throw new Error('Unknown rotation plane');
  const result = identity();
  const c = Math.cos(theta), s = Math.sin(theta);
  result[a][a] = result[b][b] = c;
  result[a][b] = -s;
  result[b][a] = s;
  return result;
}

export function multiply(a: Mat4, b: Mat4): Mat4 {
  return a.map((row, i) => row.map((_, j) =>
    a[i].reduce((sum, value, k) => sum + value * b[k][j], 0)) as Vec4) as Mat4;
}

/** Listed execution order: [XT, ZT] gives R_ZT * R_XT. */
export function compose(matrices: readonly Mat4[]): Mat4 {
  return matrices.reduce((result, matrix) => multiply(matrix, result), identity());
}

export function applyRotation(point: Vec4, matrix: Mat4): Vec4 {
  if (!point.every(Number.isFinite)) throw new Error('Point must be finite');
  return matrix.map(row => row.reduce((sum, value, i) => sum + value * point[i], 0)) as Vec4;
}

export function projectOrthographic(points: readonly Vec4[]): Vec3[] {
  if (points.some(p => !p.every(Number.isFinite))) throw new Error('Points must be finite');
  return points.map(([x, y, z]) => [x, y, z]);
}

/** Validate the full supplied rotated geometry before projecting any point. */
export function projectPerspective(
  points: readonly Vec4[], d4 = 3, margin = 0.1, epsilon = 1e-6,
): Vec3[] {
  if (![d4, margin, epsilon].every(v => Number.isFinite(v) && v > 0))
    throw new Error('d4, margin and epsilon must be positive and finite');
  if (margin / 100 < epsilon) throw new Error('margin must be at least 100 times epsilon');
  if (points.some(p => !p.every(Number.isFinite))) throw new Error('Points must be finite');
  if (points.length && (d4 < Math.max(...points.map(p => p[3])) + margin ||
    points.some(p => p[3] >= d4 || d4 - p[3] <= epsilon)))
    throw new Error("Unsafe perspective: require d4 >= max(t') + margin");
  return points.map(([x, y, z, t]) => {
    const scale = d4 / (d4 - t);
    const result: Vec3 = [x * scale, y * scale, z * scale];
    if (!result.every(Number.isFinite)) throw new Error('Perspective numerical overflow');
    return result;
  });
}

/** Inclusive source-time slice; call on canonical coordinates before rotation. */
export function sourceTimeSlice(points: readonly Vec4[], tau: number, delta: number): boolean[] {
  if (!Number.isFinite(tau) || tau < -1 || tau > 1 || !Number.isFinite(delta) || delta < 0)
    throw new Error('Invalid source-time slice');
  if (points.some(p => !p.every(Number.isFinite))) throw new Error('Points must be finite');
  return points.map(p => Math.abs(p[3] - tau) <= delta);
}
