(function () {
  var f = document.getElementById('demo-form');
  if (!f) return;
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var name = f.name.value.trim().slice(0, 60);
    var who = f.who.value;
    if (!name) { f.name.focus(); return; }
    var msg = 'Hi, my name is ' + name + '. I am a ' + who.toLowerCase() +
      '. I want to join the free demo class on 19 Dec 2026.';
    window.location.href = 'https://wa.me/917036768673?text=' + encodeURIComponent(msg);
  });
})();
