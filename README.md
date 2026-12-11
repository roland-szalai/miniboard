# MiniBoard
Egyszerű üzenőfal. Nginx frontend → Flask API (2 replika) → PostgreSQL + volume. Két overlay hálózat, jelszó nélküli PostgreSQL (trust). Egy node-os Swarm.

## Telepítés
Docker, Git és Docker Hub fiók szükséges. A saját Docker Hub felhasználónevet add meg:
```bash
export DOCKER_USER=sajatnev
docker login
docker build -t $DOCKER_USER/miniboard-frontend:1.0 frontend
docker build -t $DOCKER_USER/miniboard-backend:1.0 backend
docker push $DOCKER_USER/miniboard-frontend:1.0
docker push $DOCKER_USER/miniboard-backend:1.0
# Ha még nincs Swarm:
docker swarm init --advertise-addr eth0
docker stack deploy --with-registry-auth -c stack.yml miniboard
```
Nyisd meg: http://localhost:8080

## Tesztek (végrehajtandók)
- Mentés, oldalfrissítés, visszaolvasás.
- `docker service scale miniboard_backend=3`, majd `docker stack services miniboard`.
- `docker ps --filter label=com.docker.swarm.service.name=miniboard_backend`, majd `docker kill <konténerazonosító>` és `docker service ps miniboard_backend`.
- `docker service update --force miniboard_database`, várd meg az indulást, frissítsd az oldalt.
- `cloudflared tunnel --url http://localhost:8080`, nyisd meg a kapott URL-t másik hálózatról.

Nyilvános URL: kitöltendő. Teszteredmények: kitöltendők valós képernyőképekkel.
Korlátok: az adatbázis trust hitelesítése csak izolált tesztkörnyezethez alkalmas; a belső adathálózat tagjai jelszó nélkül hozzáférnek. A biztonsági értékelésnél pontlevonás lehetséges. nincs bejelentkezés, csak tesztadatok; ideiglenes tunnel; egy node nem biztosít node-szintű hibatűrést. A volume helyi. A tunnel leállítandó a bemutató után.

## Architektúra
```mermaid
flowchart TD
 A[Böngésző] --> B[Cloudflare tunnel]
 B --> C[Nginx :8080]
 C --> D[Flask API - 2 replika]
 D --> E[PostgreSQL]
 E --> F[dbdata volume]
```
A frontend és backend a web overlay hálózaton, a backend és adatbázis a belső data overlay hálózaton kommunikál. Csak a frontend portja publikált.

Korábbi jelszavas adatbázis esetén a meglévő volume hitelesítése nem változik automatikusan. Új, üres tesztadatbázishoz használj új volume-ot vagy külön stacknevet.
