import { createFileRoute } from "@tanstack/react-router";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { env } from "@/env";

const API_URL = env.VITE_API_URL.replace(/\/+$/u, "");

interface Player {
  id: number;
  name: string;
  country: string;
  team_name: string | null;
}

interface Match {
  id: number;
  stage: string;
  round_number: number | null;
  player1_id: number;
  player2_id: number;
  player1_score: number;
  player2_score: number;
  status: string;
  scheduled_date: string | null;
}

async function fetchPlayers(): Promise<Player[]> {
  const res = await fetch(`${API_URL}/api/v1/players`);
  if (!res.ok) throw new Error("Failed to fetch players");
  return res.json();
}

async function fetchMatches(): Promise<Match[]> {
  const res = await fetch(`${API_URL}/api/v1/matches`);
  if (!res.ok) throw new Error("Failed to fetch matches");
  return res.json();
}

async function refreshData(): Promise<{ status: string; message: string }> {
  const res = await fetch(`${API_URL}/api/v1/refresh`, { method: "POST" });
  if (!res.ok) throw new Error("Refresh failed");
  return res.json();
}

async function updateMatchScore(matchId: number, score1: number, score2: number): Promise<Match> {
  const res = await fetch(`${API_URL}/api/v1/matches/${matchId}/score`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ player1_score: score1, player2_score: score2, status: "completed" }),
  });
  if (!res.ok) throw new Error("Failed to update score");
  return res.json();
}

function StageBadge({ stage }: { stage: string }) {
  const colors: Record<string, string> = {
    group: "bg-blue-100 text-blue-800",
    round_of_32: "bg-green-100 text-green-800",
    round_of_16: "bg-yellow-100 text-yellow-800",
    quarter_final: "bg-orange-100 text-orange-800",
    semi_final: "bg-red-100 text-red-800",
    final: "bg-purple-100 text-purple-800",
  };
  const labels: Record<string, string> = {
    group: "Phase de groupes",
    round_of_32: "32èmes",
    round_of_16: "16èmes",
    quarter_final: "Quarts",
    semi_final: "Demi-finales",
    final: "Finale",
  };
  return (
    <span className={`px-2 py-1 rounded-full text-xs font-medium ${colors[stage] ?? "bg-gray-100 text-gray-800"}`}>
      {labels[stage] ?? stage}
    </span>
  );
}

function StatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    scheduled: "bg-gray-100 text-gray-600",
    live: "bg-red-100 text-red-700 animate-pulse",
    completed: "bg-green-100 text-green-700",
  };
  const labels: Record<string, string> = {
    scheduled: "À venir",
    live: "En direct",
    completed: "Terminé",
  };
  return (
    <span className={`px-2 py-1 rounded-full text-xs font-medium ${colors[status] ?? "bg-gray-100"}`}>
      {labels[status] ?? status}
    </span>
  );
}

function MatchCard({ match, players }: { match: Match; players: Player[] }) {
  const queryClient = useQueryClient();
  const [score1, setScore1] = useState(match.player1_score);
  const [score2, setScore2] = useState(match.player2_score);
  const [editing, setEditing] = useState(false);

  const player1 = players.find((p) => p.id === match.player1_id);
  const player2 = players.find((p) => p.id === match.player2_id);

  const updateScore = useMutation({
    mutationFn: () => updateMatchScore(match.id, score1, score2),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["matches"] });
      setEditing(false);
    },
  });

  return (
    <div className="border rounded-lg p-4 bg-white shadow-sm">
      <div className="flex justify-between items-center mb-2">
        <StageBadge stage={match.stage} />
        <StatusBadge status={match.status} />
      </div>
      <div className="flex items-center justify-between gap-4">
        <div className="flex-1 text-right">
          <div className="font-semibold">{player1?.name ?? `Joueur #${match.player1_id}`}</div>
          <div className="text-sm text-gray-500">{player1?.country}</div>
        </div>
        <div className="flex items-center gap-2">
          {editing ? (
            <>
              <input
                type="number"
                value={score1}
                onChange={(e) => setScore1(parseInt(e.target.value) || 0)}
                className="w-16 text-center border rounded px-2 py-1"
                min={0}
              />
              <span className="text-gray-400">-</span>
              <input
                type="number"
                value={score2}
                onChange={(e) => setScore2(parseInt(e.target.value) || 0)}
                className="w-16 text-center border rounded px-2 py-1"
                min={0}
              />
              <button
                onClick={() => updateScore.mutate()}
                className="px-3 py-1 bg-green-600 text-white rounded text-sm"
                disabled={updateScore.isPending}
              >
                {updateScore.isPending ? "..." : "OK"}
              </button>
              <button
                onClick={() => setEditing(false)}
                className="px-3 py-1 bg-gray-300 rounded text-sm"
              >
                Annuler
              </button>
            </>
          ) : (
            <>
              <button
                onClick={() => setEditing(true)}
                className="text-2xl font-bold px-4 py-2 bg-gray-100 rounded hover:bg-gray-200"
              >
                {match.player1_score} - {match.player2_score}
              </button>
            </>
          )}
        </div>
        <div className="flex-1">
          <div className="font-semibold">{player2?.name ?? `Joueur #${match.player2_id}`}</div>
          <div className="text-sm text-gray-500">{player2?.country}</div>
        </div>
      </div>
      {match.scheduled_date && (
        <div className="text-xs text-gray-400 mt-2 text-center">
          {new Date(match.scheduled_date).toLocaleString("fr-FR")}
        </div>
      )}
    </div>
  );
}

function Dashboard() {
  const queryClient = useQueryClient();
  const [showAddPlayer, setShowAddPlayer] = useState(false);
  const [newPlayer, setNewPlayer] = useState({ name: "", country: "" });

  const { data: players = [], isLoading: playersLoading } = useQuery({
    queryKey: ["players"],
    queryFn: fetchPlayers,
  });

  const { data: matches = [], isLoading: matchesLoading } = useQuery({
    queryKey: ["matches"],
    queryFn: fetchMatches,
  });

  const refreshMutation = useMutation({
    mutationFn: refreshData,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["players"] });
      queryClient.invalidateQueries({ queryKey: ["matches"] });
    },
  });

  const addPlayerMutation = useMutation({
    mutationFn: async () => {
      const res = await fetch(`${API_URL}/api/v1/players`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newPlayer),
      });
      if (!res.ok) throw new Error("Failed to add player");
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["players"] });
      setShowAddPlayer(false);
      setNewPlayer({ name: "", country: "" });
    },
  });

  const liveMatches = matches.filter((m) => m.status === "live");
  const upcomingMatches = matches.filter((m) => m.status === "scheduled");
  const completedMatches = matches.filter((m) => m.status === "completed");

  return (
    <main className="mx-auto max-w-4xl p-4 space-y-6">
      <header className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold">🏆 Coupe du Monde de Fléchettes PDC 2026/2027</h1>
          <p className="text-gray-500 text-sm">Suivi du tournoi</p>
        </div>
        <button
          onClick={() => refreshMutation.mutate()}
          disabled={refreshMutation.isPending}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
        >
          {refreshMutation.isPending ? "⏳ Mise à jour..." : "🔄 Rafraîchir"}
        </button>
      </header>

      {refreshMutation.isSuccess && (
        <div className="p-3 bg-green-50 text-green-700 rounded-lg text-sm">
          {refreshMutation.data.message}
        </div>
      )}
      {refreshMutation.isError && (
        <div className="p-3 bg-red-50 text-red-700 rounded-lg text-sm">
          Erreur lors de la mise à jour
        </div>
      )}

      <section>
        <div className="flex justify-between items-center mb-3">
          <h2 className="text-lg font-semibold">Joueurs ({players.length})</h2>
          <button
            onClick={() => setShowAddPlayer(!showAddPlayer)}
            className="px-3 py-1 bg-gray-200 rounded text-sm hover:bg-gray-300"
          >
            {showAddPlayer ? "Annuler" : "+ Ajouter"}
          </button>
        </div>
        {showAddPlayer && (
          <div className="mb-3 p-3 border rounded-lg bg-gray-50 flex gap-2">
            <input
              type="text"
              placeholder="Nom du joueur"
              value={newPlayer.name}
              onChange={(e) => setNewPlayer({ ...newPlayer, name: e.target.value })}
              className="flex-1 px-3 py-2 border rounded"
            />
            <input
              type="text"
              placeholder="Pays"
              value={newPlayer.country}
              onChange={(e) => setNewPlayer({ ...newPlayer, country: e.target.value })}
              className="w-32 px-3 py-2 border rounded"
            />
            <button
              onClick={() => addPlayerMutation.mutate()}
              disabled={addPlayerMutation.isPending || !newPlayer.name || !newPlayer.country}
              className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
            >
              Ajouter
            </button>
          </div>
        )}
        {playersLoading ? (
          <p className="text-gray-500">Chargement...</p>
        ) : players.length === 0 ? (
          <p className="text-gray-500 italic">Aucun joueur. Ajoutez-en ou cliquez sur Rafraîchir.</p>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
            {players.map((p) => (
              <div key={p.id} className="p-2 border rounded bg-white">
                <div className="font-medium text-sm">{p.name}</div>
                <div className="text-xs text-gray-500">{p.country}</div>
              </div>
            ))}
          </div>
        )}
      </section>

      <section>
        <h2 className="text-lg font-semibold mb-3">Matchs en direct ({liveMatches.length})</h2>
        {liveMatches.length === 0 ? (
          <p className="text-gray-500 italic">Aucun match en direct</p>
        ) : (
          <div className="space-y-3">
            {liveMatches.map((m) => (
              <MatchCard key={m.id} match={m} players={players} />
            ))}
          </div>
        )}
      </section>

      <section>
        <h2 className="text-lg font-semibold mb-3">Matchs à venir ({upcomingMatches.length})</h2>
        {upcomingMatches.length === 0 ? (
          <p className="text-gray-500 italic">Aucun match à venir</p>
        ) : (
          <div className="space-y-3">
            {upcomingMatches.map((m) => (
              <MatchCard key={m.id} match={m} players={players} />
            ))}
          </div>
        )}
      </section>

      <section>
        <h2 className="text-lg font-semibold mb-3">Matchs terminés ({completedMatches.length})</h2>
        {completedMatches.length === 0 ? (
          <p className="text-gray-500 italic">Aucun match terminé</p>
        ) : (
          <div className="space-y-3">
            {completedMatches.map((m) => (
              <MatchCard key={m.id} match={m} players={players} />
            ))}
          </div>
        )}
      </section>
    </main>
  );
}

export const Route = createFileRoute("/")({
  component: Dashboard,
});
