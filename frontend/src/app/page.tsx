'use client';
import { useState } from 'react';

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [niveau, setNiveau] = useState("3ème");
  const [loading, setLoading] = useState(false);

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('niveau', niveau);

    // Appel vers ton Python
    const res = await fetch('http://localhost:8000/api/cours/upload', {
      method: 'POST',
      body: formData
    });

    const data = await res.json();
    setLoading(false);
    alert(`Cours stocké! ${data.nb_chunks} chapitres créés. ID: ${data.cours_id}`);
    // Ensuite tu rediriges vers /cours/[id]
    window.location.href = `/cours/${data.cours_id}`;
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="bg-white p-8 rounded-2xl shadow-lg w-full max-w-md">
        <h1 className="text-2xl font-bold mb-6">Nouveau Cours LEARN</h1>

        <label className="block mb-2 font-medium">Niveau scolaire</label>
        <select value={niveau} onChange={e => setNiveau(e.target.value)}
                className="w-full border p-3 rounded-lg mb-4">
          <option>6ème</option><option>5ème</option><option>4ème</option>
          <option>3ème</option><option>2nde</option><option>1ère</option><option>Tle</option>
        </select>

        <label className="block mb-2 font-medium">Fichier du cours (.txt)</label>
        <input type="file" accept=".txt" onChange={e => setFile(e.target.files?.[0] || null)}
               className="w-full border p-3 rounded-lg mb-6" />

        <button onClick={handleUpload} disabled={loading ||!file}
                className="w-full bg-black text-white p-3 rounded-lg font-bold disabled:bg-gray-400">
          {loading? "Génération en cours... ~1min" : "Lancer la génération + Sauvegarder en MySQL"}
        </button>

        {loading && <p className="text-sm text-gray-500 mt-4 text-center">On fait le découpage sémantique + génération Bloom que tu as validé...</p>}
      </div>
    </div>
  );
}