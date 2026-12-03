(function () {
  "use strict";
  var CONF = window.SOLAE_CONFIG || {};

  // ---------- Dépôt GitHub (pour les liens « Contribuer ») ----------
  function depot() {
    if (CONF.depot) return CONF.depot;
    var h = location.hostname;
    if (h.endsWith(".github.io")) {
      var owner = h.replace(".github.io", "");
      var repo = location.pathname.split("/").filter(Boolean)[0];
      return repo && !repo.endsWith(".html") ? owner + "/" + repo : owner + "/" + h;
    }
    return "";
  }
  function lienFormulaire(label) {
    var d = depot();
    return d ? "https://github.com/" + d + "/issues/new?template=" + label + ".yml" : "";
  }

  // ---------- CSV ----------
  function parseCSV(texte) {
    var lignes = [], ligne = [], champ = "", guillemets = false;
    texte = texte.replace(/^﻿/, "");
    for (var i = 0; i < texte.length; i++) {
      var c = texte[i];
      if (guillemets) {
        if (c === '"' && texte[i + 1] === '"') { champ += '"'; i++; }
        else if (c === '"') guillemets = false;
        else champ += c;
      } else if (c === '"') guillemets = true;
      else if (c === ",") { ligne.push(champ); champ = ""; }
      else if (c === "\n" || c === "\r") {
        if (c === "\r" && texte[i + 1] === "\n") i++;
        ligne.push(champ); champ = "";
        if (ligne.some(function (v) { return v !== ""; })) lignes.push(ligne);
        ligne = [];
      } else champ += c;
    }
    if (champ !== "" || ligne.length) { ligne.push(champ); lignes.push(ligne); }
    var entetes = lignes.shift() || [];
    return lignes.map(function (l) {
      var o = {};
      entetes.forEach(function (e, j) { o[e] = (l[j] || "").trim(); });
      return o;
    });
  }
  function charger(rubrique) {
    return fetch("data/" + rubrique + ".csv", { cache: "no-store" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(parseCSV)
      .then(function (l) {
        return l.sort(function (a, b) { return (b.date_publication || "").localeCompare(a.date_publication || ""); });
      });
  }

  // ---------- Rendu ----------
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function dateFr(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || "");
    if (!m) return esc(iso);
    var mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."];
    return +m[3] + " " + mois[+m[2] - 1] + " " + m[1];
  }
  function lienSur(url, texte) {
    return /^https?:\/\//.test(url) ? '<a href="' + esc(url) + '" target="_blank" rel="noopener">' + esc(texte) + "</a>" : "";
  }
  function mail(adr) {
    return /^[^@\s]+@[^@\s]+$/.test(adr) ? '<a href="mailto:' + esc(adr) + '">' + esc(adr) + "</a>" : esc(adr);
  }
  function badge(t, classe) { return t ? '<span class="badge ' + (classe || "") + '">' + esc(t) + "</span>" : ""; }
  function meta(libelle, valeur) { return valeur ? "<div><dt>" + libelle + "</dt><dd>" + valeur + "</dd></div>" : ""; }
  function slug(t) { return String(t || "").toLowerCase().normalize("NFD").replace(/[^a-z]/g, ""); }

  var RENDUS = {
    projets: {
      filtre: "statut",
      carte: function (p) {
        var titre = p.acronyme ? "<span class=\"acronyme\">" + esc(p.acronyme) + "</span> " + esc(p.titre) : esc(p.titre);
        return '<article class="carte">' +
          '<div class="badges">' + badge(p.statut, "statut-" + slug(p.statut)) + badge(p.financeur) + "</div>" +
          "<h3>" + titre + "</h3>" +
          (p.description ? "<p>" + esc(p.description) + "</p>" : "") +
          "<dl>" + meta("Porteur·se", esc(p.porteur)) + meta("Équipe", esc(p.equipe)) +
          meta("Appel", esc(p.appel)) + meta("Date limite", dateFr(p.date_limite)) +
          meta("Partenaires", esc(p.partenaires)) + meta("Contact", mail(p.contact)) + "</dl>" +
          (p.lien ? '<p class="liens">' + lienSur(p.lien, "En savoir plus →") + "</p>" : "") +
          '<p class="publie">Publié le ' + dateFr(p.date_publication) + "</p></article>";
      }
    },
    publications: {
      filtre: "type",
      carte: function (p) {
        var doi = p.doi ? (/^https?:/.test(p.doi) ? p.doi : "https://doi.org/" + p.doi) : "";
        return '<article class="carte">' +
          '<div class="badges">' + badge(p.type) + badge(p.annee, "discret") + "</div>" +
          "<h3>" + esc(p.titre) + "</h3>" +
          '<p class="auteurs">' + esc(p.auteurs) + "</p>" +
          '<p class="revue"><em>' + esc(p.revue) + "</em>" + (p.annee ? " (" + esc(p.annee) + ")" : "") + "</p>" +
          (p.resume_court ? "<p>" + esc(p.resume_court) + "</p>" : "") +
          "<dl>" + meta("Équipe", esc(p.equipe)) + "</dl>" +
          '<p class="liens">' + (doi ? lienSur(doi, "DOI : " + p.doi.replace(/^https?:\/\/doi\.org\//, "")) : "") +
          (p.lien ? " " + lienSur(p.lien, "Lien →") : "") + "</p>" +
          '<p class="publie">Publié le ' + dateFr(p.date_publication) + "</p></article>";
      }
    },
    arrivants: {
      filtre: "statut",
      carte: function (p) {
        var initiales = String(p.nom || "?").replace(/\[.*?\]/g, "").trim().split(/\s+/).map(function (m) { return m[0]; }).slice(0, 2).join("");
        return '<article class="carte personne">' +
          '<div class="avatar" aria-hidden="true">' + esc(initiales.toUpperCase()) + "</div>" +
          "<div>" +
          '<div class="badges">' + badge(p.statut) + "</div>" +
          "<h3>" + esc(p.nom) + "</h3>" +
          (p.sujet ? '<p class="sujet">' + esc(p.sujet) + "</p>" : "") +
          (p.presentation ? "<blockquote>" + esc(p.presentation) + "</blockquote>" : "") +
          "<dl>" + meta("Équipe", esc(p.equipe)) + meta("Arrivée", dateFr(p.date_arrivee)) +
          meta("Jusqu'au", dateFr(p.date_fin)) + meta("Encadrement", esc(p.encadrement)) +
          meta("Bureau", esc(p.bureau)) + meta("Contact", mail(p.contact)) + "</dl>" +
          "</div></article>";
      }
    }
  };

  // ---------- Page d'une rubrique ----------
  function pageRubrique(rubrique, label) {
    var R = RENDUS[rubrique];
    var liste = document.getElementById("liste");
    var recherche = document.getElementById("recherche");
    var choix = document.getElementById("filtre");
    var compteur = document.getElementById("compteur");
    var donnees = [];

    function afficher() {
      var q = slug(recherche.value);
      var f = choix.value;
      var visibles = donnees.filter(function (p) {
        return (!f || p[R.filtre] === f) &&
          (!q || slug(Object.keys(p).map(function (k) { return p[k]; }).join(" ")).indexOf(q) >= 0);
      });
      compteur.textContent = visibles.length + " / " + donnees.length;
      liste.innerHTML = visibles.length ? visibles.map(R.carte).join("") :
        '<p class="vide">Aucune entrée pour le moment.</p>';
    }

    charger(rubrique).then(function (l) {
      donnees = l;
      var valeurs = Array.from(new Set(l.map(function (p) { return p[R.filtre]; }).filter(Boolean))).sort();
      choix.innerHTML = '<option value="">Tous</option>' + valeurs.map(function (v) {
        return '<option value="' + esc(v) + '">' + esc(v) + "</option>";
      }).join("");
      afficher();
    }).catch(function () {
      liste.innerHTML = '<p class="vide">Impossible de charger les données (data/' + rubrique + ".csv).</p>";
    });
    recherche.addEventListener("input", afficher);
    choix.addEventListener("change", afficher);
  }

  // ---------- Accueil ----------
  function accueil() {
    Object.keys(RENDUS).forEach(function (rubrique) {
      var zone = document.getElementById("dernier-" + rubrique);
      if (!zone) return;
      charger(rubrique).then(function (l) {
        zone.innerHTML = l.length ? l.slice(0, 3).map(RENDUS[rubrique].carte).join("") :
          '<p class="vide">Rien pour le moment.</p>';
      }).catch(function () { zone.innerHTML = '<p class="vide">Données indisponibles.</p>'; });
    });
  }

  // ---------- Commun ----------
  document.addEventListener("DOMContentLoaded", function () {
    var corps = document.body;
    document.querySelectorAll("[data-formulaire]").forEach(function (a) {
      var url = lienFormulaire(a.getAttribute("data-formulaire"));
      if (url) { a.href = url; a.target = "_blank"; a.rel = "noopener"; }
      else if (CONF.contactModeration) a.href = "mailto:" + CONF.contactModeration;
      else a.removeAttribute("href");
    });
    document.querySelectorAll("[data-contact-moderation]").forEach(function (el) {
      if (CONF.contactModeration) el.innerHTML = 'Pas de compte GitHub ? Écrivez à ' + mail(CONF.contactModeration) + '.';
    });
    var page = location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll("nav a").forEach(function (a) {
      if (a.getAttribute("href") === page) a.setAttribute("aria-current", "page");
    });
    if (corps.dataset.rubrique) pageRubrique(corps.dataset.rubrique, corps.dataset.label);
    else accueil();
  });
})();
