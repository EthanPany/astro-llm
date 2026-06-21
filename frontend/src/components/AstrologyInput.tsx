import "./AstrologyInput.css";

export interface BirthForm {
  name: string;
  date: string;
  time: string;
  city: string; // key into CITIES, or ""
}

export const CITIES: Record<string, { label: string; lat: number; lon: number }> = {
  "": { label: "— 不填 / skip —", lat: 0, lon: 0 },
  sf: { label: "San Francisco", lat: 37.7749, lon: -122.4194 },
  nyc: { label: "New York", lat: 40.7128, lon: -74.006 },
  london: { label: "London", lat: 51.5074, lon: -0.1278 },
  beijing: { label: "Beijing", lat: 39.9042, lon: 116.4074 },
  shanghai: { label: "Shanghai", lat: 31.2304, lon: 121.4737 },
  tokyo: { label: "Tokyo", lat: 35.6762, lon: 139.6503 },
  bangalore: { label: "Bangalore", lat: 12.9716, lon: 77.5946 },
  singapore: { label: "Singapore", lat: 1.3521, lon: 103.8198 },
};

export function AstrologyInput({ value, onChange }: { value: BirthForm; onChange: (v: BirthForm) => void }) {
  const set = (patch: Partial<BirthForm>) => onChange({ ...value, ...patch });
  return (
    <div className="astro-form">
      <div className="af-row">
        <label className="af-field">
          <span>名字 / Name</span>
          <input
            type="text"
            placeholder="你的名字"
            value={value.name}
            onChange={(e) => set({ name: e.target.value })}
          />
        </label>
      </div>
      <div className="af-row two">
        <label className="af-field">
          <span>生日 / Birthday</span>
          <input type="date" value={value.date} onChange={(e) => set({ date: e.target.value })} />
        </label>
        <label className="af-field">
          <span>出生时间 / Time</span>
          <input type="time" value={value.time} onChange={(e) => set({ time: e.target.value })} />
        </label>
      </div>
      <div className="af-row">
        <label className="af-field">
          <span>出生地 / Birthplace (optional)</span>
          <select value={value.city} onChange={(e) => set({ city: e.target.value })}>
            {Object.entries(CITIES).map(([k, c]) => (
              <option key={k} value={k}>
                {c.label}
              </option>
            ))}
          </select>
        </label>
      </div>
      <p className="af-hint muted">
        生日决定星座，姓名与生日推算生命灵数 —— 我们用它和每个模型的「出生」（发布时间 + 总部坐标）做星象配对。
        Birthday → sun sign; name + date → life-path. We chart each model from its release moment + HQ.
      </p>
    </div>
  );
}
