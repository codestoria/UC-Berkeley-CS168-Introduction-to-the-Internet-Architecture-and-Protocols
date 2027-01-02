# DNS: Bridging Human Names and IP Addresses

> Based on UC Berkeley CS168 Lecture 15 (Part 2).

## Table of Contents

- [1. Why DNS Exists](#1-why-dns-exists)
  - [1.1 IP Addresses Are for Machines, Names Are for Humans](#11-ip-addresses-are-for-machines-names-are-for-humans)
  - [1.2 What DNS Does](#12-what-dns-does)
- [2. A Brief History of Name-to-Address Mapping](#2-a-brief-history-of-name-to-address-mapping)
  - [2.1 Early Use of IP Addresses](#21-early-use-of-ip-addresses)
  - [2.2 The `hosts.txt` File](#22-the-hoststxt-file)
  - [2.3 From a Shared File to DNS](#23-from-a-shared-file-to-dns)
- [3. DNS Design Goals](#3-dns-design-goals)
- [4. Name Servers](#4-name-servers)
  - [4.1 What a Name Server Is](#41-what-a-name-server-is)
  - [4.2 Why One Name Server Is Not Enough](#42-why-one-name-server-is-not-enough)
- [5. Two Core Ideas: Redirection and Hierarchy](#5-two-core-ideas-redirection-and-hierarchy)
  - [5.1 Redirection](#51-redirection)
  - [5.2 Hierarchy](#52-hierarchy)
  - [5.3 Why the Combination Works](#53-why-the-combination-works)
- [6. A DNS Lookup Walkthrough](#6-a-dns-lookup-walkthrough)
- [7. Summary and Trade-offs](#7-summary-and-trade-offs)

---

## 1. Why DNS Exists

DNS is an application-layer protocol, at Layer 7. Its job is to translate human-readable domain names into machine-readable IP addresses.

This sounds simple, but it solves a fundamental mismatch between people and machines.

### 1.1 IP Addresses Are for Machines, Names Are for Humans

An IP address is the numeric address that routers use to forward packets across the Internet. IP addresses are good for machines because they are hierarchical. That hierarchy makes routing scalable: routers can aggregate ranges of IP addresses in their forwarding tables instead of storing a separate route for every host.

But IP addresses are bad for humans. They are hard to remember, and they carry no useful meaning. If the Internet used only IP addresses, you would need to memorize Google's IP address, Zoom's IP address, Amazon's IP address, and so on.

Human-readable names such as `www.google.com` or `maps.google.com` are meaningful to people. But machines cannot route packets using those names. A router needs an IP address.

So we have a gap:

- Humans want meaningful names.
- Routers need numeric IP addresses.

DNS bridges this gap.

### 1.2 What DNS Does

When you type a domain name into a browser, your computer performs a **DNS lookup** to translate that name into an IP address. Only after it has the IP address can it create an IP packet and send it to the destination.

In other words, DNS is the name-to-address translation service that lets people use names while the network continues to route on IP addresses.

---

## 2. A Brief History of Name-to-Address Mapping

DNS did not appear all at once. It replaced an earlier, simpler approach that did not scale.

### 2.1 Early Use of IP Addresses

Early Internet applications often used IP addresses directly. To log into a remote machine, you might type `telnet` followed by an IP address. To transfer files, you might use FTP with an IP address. To send email, you might specify a user at a particular computer's IP address.

This worked, but it required people to remember numeric addresses. That was not practical as the Internet grew.

### 2.2 The `hosts.txt` File

The original solution was a file called `hosts.txt`. It mapped names to IP addresses.

The file was literally photocopied and passed around. One person maintained it, and users exchanged paper copies.

This had obvious problems:

- It was tedious to copy and distribute.
- Different users could have different copies.
- Copies could become outdated.
- The same command could behave differently on different computers.

The first improvement was to make the file machine-readable and transfer it over the Internet. But scaling and consistency problems remained. As the Internet grew, the file became huge and hard to maintain. FTP transfers could fail halfway, leaving inconsistent copies.

### 2.3 From a Shared File to DNS

In 1983, DNS was developed. It was designed to be scalable, and it has lasted until today with relatively few fundamental changes.

The key lesson from this history is that a single global file cannot support a global Internet. DNS needed a different structure.

---

## 3. DNS Design Goals

DNS must satisfy several goals at the same time:

1. **Scalability**: The Internet has billions of hosts and many lookups per second. A single global file cannot work.
2. **Availability**: DNS must be available 24/7. If DNS goes down, users cannot resolve names, and most Internet use stops.
3. **Lightweight and fast**: Almost every connection uses DNS. If DNS is slow, everything is slow.
4. **Support for updates**: Organizations can change IP addresses. DNS must reflect those changes.
5. **Support for many lookups**: Users resolve names constantly.

These goals explain why DNS is not a single server or a single file. It must be distributed, highly available, fast, and maintainable.

---

## 4. Name Servers

### 4.1 What a Name Server Is

Instead of one global file, DNS uses **name servers**. A name server is a computer on the Internet whose job is to answer DNS queries.

A client sends a query such as:

> What is the IP address of `www.google.com`?

The name server looks up the answer in its database and sends back the IP address.

Name servers themselves have names and IP addresses, just like other hosts. They are ordinary computers on the Internet, but their application-level job is to answer DNS requests.

### 4.2 Why One Name Server Is Not Enough

A single name server would be simple, but it would not scale and would be a single point of failure. If that one server failed, name resolution would fail for everyone.

Therefore, DNS uses many name servers around the world.

But with many name servers, a new question arises: **which server should you ask?**

DNS solves this with two core ideas: redirection and hierarchy.

---

## 5. Two Core Ideas: Redirection and Hierarchy

### 5.1 Redirection

If a name server knows the answer, it returns the answer. If it does not know the answer, it must redirect the client to another name server that can help.

Redirection is what allows DNS to be distributed. No single server needs to know everything.

### 5.2 Hierarchy

Name servers are organized in a tree. Each server is responsible for a portion of the domain name space.

For example:

- The **root server** is at the top. It does not know every host, but it can direct you to the right top-level domain server.
- A `.edu` server is responsible for `.edu` names. It can answer or redirect to a more specific server.
- A `berkeley.edu` server is responsible for names under `berkeley.edu`.
- A `cs.berkeley.edu` server may be responsible for names under that subdomain.

A simplified view looks like this:

```text
root
├── .com
├── .edu
│   └── berkeley.edu
│       └── eecs.berkeley.edu
└── ...
```

If a server cannot answer, it redirects downward in the tree, closer to the server that can answer.

### 5.3 Why the Combination Works

Redirection alone would leave the client guessing which server to ask next. Hierarchy alone would still require some way to move from one level to another. Combining redirection and hierarchy gives DNS its scalable structure:

- The hierarchy organizes responsibility.
- Redirection moves the client toward the server that can answer.

This is the core architectural idea behind DNS.

---

## 6. A DNS Lookup Walkthrough

Suppose you want to resolve `eecs.berkeley.edu`.

1. **Check the local cache.**  
   Your computer first checks whether it already has the answer cached. If so, it can use it immediately.

2. **Ask the root server.**  
   If the answer is not cached, your computer starts at a root name server. You know the root can either answer or redirect you.

3. **Root redirects to `.edu`.**  
   The root server does not know the final IP address, but it tells you which `.edu` name server to ask.

4. **`.edu` redirects to `berkeley.edu`.**  
   The `.edu` server directs you to the Berkeley name server.

5. **The Berkeley server returns the answer.**  
   The authoritative server returns the IP address for `eecs.berkeley.edu`.

6. **Cache the answer.**  
   Your computer stores the result so future lookups are faster.

This is the conceptual DNS lookup process. Every query starts at the root if no cached answer is available, because the root is the one server you know can either answer or tell you whom to ask next.

---

## 7. Summary and Trade-offs

DNS translates human-readable domain names into IP addresses. It replaced the old `hosts.txt` file, which did not scale. DNS uses many name servers, redirection, and a tree hierarchy.

A lookup checks the cache, starts at the root, follows redirections down the hierarchy, and caches the answer.

The central theme is that Internet protocols are shaped by trade-offs. DNS must balance scalability, availability, speed, and consistency. Understanding these trade-offs is more important than memorizing any single mechanism.

| DNS Goal | Why It Matters | Design Consequence |
|---|---|---|
| Scalability | Billions of hosts and many lookups per second | Many name servers instead of one global file |
| Availability | DNS failure stops most Internet use | Distributed servers, not a single point of failure |
| Speed | Almost every connection uses DNS | Caching and lightweight queries |
| Updates | Organizations change IP addresses | Name servers can return current answers |
| Many lookups | Users resolve names constantly | Hierarchical, redirect-based lookup structure |

The key idea is simple: people need names, machines need IP addresses, and DNS connects the two through a scalable hierarchy of name servers.
