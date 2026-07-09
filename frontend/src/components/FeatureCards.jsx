// featurecards.jsx
export default function FeatureCards() {
  const cards = [
    {
      title: "Drug Information",
      desc: "Medication details and side effects"
    },
    {
      title: "Lab Analysis",
      desc: "Analyze blood reports and PDFs"
    },
    {
      title: "Medical Research",
      desc: "Latest medical knowledge"
    },
    {
      title: "Appointments",
      desc: "Book and manage appointments"
    }
  ];

  return (
    <div className="cards">
      {cards.map((card, index) => (
        <div className="card" key={index}>
          <h3>{card.title}</h3>
          <p>{card.desc}</p>
        </div>
      ))}
    </div>
  );
}