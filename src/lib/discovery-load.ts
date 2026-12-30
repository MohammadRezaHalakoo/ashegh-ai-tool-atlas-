/** Per-catalogue single-flight promise. Retain success even before React commits state;
 * errors release the same flight so an explicit retry can load again. */
export function createSingleFlight<T>() {
  let current: Promise<T> | null = null;
  return {
    run(load: () => Promise<T>): { promise: Promise<T>; started: boolean } {
      if (current) return { promise: current, started: false };
      const promise = Promise.resolve().then(load);
      current = promise;
      void promise.catch(() => { if (current === promise) current = null; });
      return { promise, started: true };
    },
  };
}
