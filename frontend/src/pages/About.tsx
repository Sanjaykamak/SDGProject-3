import type { ReactNode } from "react";
import { PageHeader } from "../components/ui";

export default function About() {
  return (
    <div className="max-w-4xl space-y-6">
      <PageHeader
        title="About AI CropGuard"
        subtitle="An AI-powered agricultural decision-support prototype. It does not claim to solve the SDGs."
      />
      <Section title="What is AI CropGuard?">
        AI CropGuard is a local decision-support application that combines crop disease-risk prediction, irrigation
        requirement estimation, yield prediction, weather and soil analysis, and actionable recommendations. It is built
        as an academic/research prototype for demonstration in Telangana, India.
      </Section>
      <Section title="What agricultural problem does it address?">
        Farm operators often face connected questions: is the crop at risk, might disease pressure be rising, is
        irrigation needed, and what yield is plausible? CropGuard connects those questions in one workflow instead of
        treating them as isolated tools.
      </Section>
      <Section title="How does disease-risk prediction work?">
        A RandomForestClassifier is trained on synthetic demonstration records. It estimates a risk category (LOW,
        MODERATE, HIGH, CRITICAL) and a probability. This is disease <em>risk</em> prediction, not biological diagnosis.
      </Section>
      <Section title="How does irrigation prediction work?">
        A RandomForestRegressor estimates millimetres of irrigation from crop, weather, soil moisture, recent irrigation
        and related variables. Litres are derived as mm × 10,000 × hectares. The estimate is not a field prescription.
      </Section>
      <Section title="How does yield prediction work?">
        A second RandomForestRegressor estimates tonnes per hectare. A range is shown using the 80th-percentile absolute
        residual from the held-out synthetic test set. That is an error-spread display, not a statistical confidence
        interval.
      </Section>
      <Section title="What data is used? Why synthetic data?">
        The initial dataset is labelled SYNTHETIC DEMONSTRATION DATA. It is generated with seasonal Telangana-like
        weather patterns, crop-specific ranges and realistic noise. It is not government data, sensor data, or a real
        farm survey. Synthetic data lets the prototype train and run locally without paid APIs or restricted datasets.
      </Section>
      <Section title="SDG alignment">
        CropGuard is mapped to SDG 2 (Zero Hunger) through yield and crop-health decision support; SDG 6 (Clean Water
        and Sanitation) through irrigation and estimated potential water savings; SDG 12 (Responsible Consumption and
        Production) through reducing unnecessary irrigation where moisture is already high; and SDG 13 (Climate Action)
        through heat-stress and water-scarcity scenario analysis. Alignment means the prototype explores these themes. It
        does not claim to achieve the goals.
      </Section>
      <Section title="What makes the project novel?">
        The novelty is system integration, not inventing crop-disease AI. The workflow is: crop condition → disease-risk
        prediction → irrigation requirement → yield prediction → water-efficiency analysis → risk prioritization →
        actionable recommendation.
      </Section>
      <Section title="Technology stack">
        React, TypeScript, Vite, Tailwind CSS, Recharts, Leaflet/OpenStreetMap, FastAPI, Pydantic, SQLAlchemy, SQLite,
        scikit-learn, pandas, NumPy and joblib. The application is designed to run locally.
      </Section>
      <Section title="Limitations">
        Models are trained on synthetic data. Metrics are not real-world agricultural accuracy. The system cannot confirm
        a disease, replace agronomists, or issue official irrigation schedules. Demo farm coordinates are illustrative.
      </Section>
      <Section title="Future development">
        Possible next steps include labelled field data, local weather station feeds, soil lab results, farmer-reported
        symptoms, and independent agronomic evaluation.
      </Section>
      <blockquote className="rounded-md border border-slate-300 bg-slate-50 p-5 text-sm text-slate-700">
        AI CropGuard is an academic/research decision-support prototype. Predictions are estimates generated using
        demonstration data and should not replace professional agricultural advice, field inspection, laboratory testing,
        or government agricultural guidance.
      </blockquote>
    </div>
  );
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="panel-pad">
      <h2 className="mb-2 text-base font-semibold text-slate-900">{title}</h2>
      <div className="text-sm leading-relaxed text-slate-600">{children}</div>
    </section>
  );
}
