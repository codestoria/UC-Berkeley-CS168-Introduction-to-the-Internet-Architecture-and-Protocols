# Congestion Control: Motivation, Challenges, and Design Space

> Based on UC Berkeley CS168 Lecture 12 (Part 2: Congestion Control).

## Table of Contents

- [1. Why Congestion Control Is Needed](#1-why-congestion-control-is-needed)
  - [1.1 Congestion Causes Delay and Loss](#11-congestion-causes-delay-and-loss)
  - [1.2 Delay Explodes Before Loss Begins](#12-delay-explodes-before-loss-begins)
  - [1.3 The 1986 Congestion Collapse](#13-the-1986-congestion-collapse)
  - [1.4 Congestion Control Was Added to the Operating System](#14-congestion-control-was-added-to-the-operating-system)
- [2. Why Congestion Control Is Hard](#2-why-congestion-control-is-hard)
  - [2.1 The Sender Does Not Know the Bottleneck](#21-the-sender-does-not-know-the-bottleneck)
  - [2.2 Shared Links Create Fairness Problems](#22-shared-links-create-fairness-problems)
  - [2.3 It Is a Global Problem Without a Global View](#23-it-is-a-global-problem-without-a-global-view)
  - [2.4 Congestion Control as Resource Allocation](#24-congestion-control-as-resource-allocation)
- [3. Design Goals and the Solution Space](#3-design-goals-and-the-solution-space)
  - [3.1 Four Goals to Balance](#31-four-goals-to-balance)
  - [3.2 Reservations](#32-reservations)
  - [3.3 Pricing](#33-pricing)
  - [3.4 Dynamic Adjustment](#34-dynamic-adjustment)
- [4. Summary](#4-summary)

---

## 1. Why Congestion Control Is Needed

Congestion control was not part of the original TCP design. It was added after a serious problem: **congestion collapse**.

### 1.1 Congestion Causes Delay and Loss

Routers have queues. If packets arrive faster than a router can forward them, they wait in a queue. If the queue fills up, the router drops packets.

Congestion therefore causes two bad outcomes:

- **Delay**: packets wait in queues and arrive later.
- **Loss**: packets are dropped when queues overflow.

Both hurt performance. A transport protocol should avoid pushing the network into this state.

### 1.2 Delay Explodes Before Loss Begins

A key insight is that delay becomes very bad even before the network reaches 100% utilization. As load increases, queueing delay grows slowly at first and then very quickly. By the time the network is close to dropping packets, queues are already long and delay is already severe.

So "not dropping packets" is not a good enough goal. We want to keep the network busy without letting queues and delay explode. If we send too little, we waste bandwidth. If we send too much, we cause congestion. Congestion control must find the middle ground.

### 1.3 The 1986 Congestion Collapse

In the original TCP, the only sending limit was flow control. There was no congestion control. If the network dropped packets, TCP retransmitted them, but it did not reduce its sending rate.

In 1986 (a classic case documented around the UC Berkeley–LBL link), this led to a **congestion collapse**. A critical backbone link became flooded. Routers dropped packets, and senders responded by retransmitting more packets, which flooded the link even more. The link's throughput collapsed from about 32 kbps (32,000 bits per second) to about 40 bps.

This was not a clean, planned problem. It was a failure caused by everyone sending as fast as possible and retransmitting aggressively when packets were lost. The fix was to make TCP back off when it detected congestion.

### 1.4 Congestion Control Was Added to the Operating System

The researchers who fixed the problem worked on an operating system, so they had access to the TCP implementation. They added congestion control directly to TCP in the operating system. Routers were not changed.

This historical detail matters. Congestion control was not designed from scratch as part of a clean architecture. It was added as a patch to TCP after the problem appeared. That is why TCP congestion control has an ad hoc, evolutionary flavor. Since then, the algorithm has been improved, but the basic idea — detect congestion and slow down — has remained.

---

## 2. Why Congestion Control Is Hard

Congestion control is difficult because the sender does not have a global view of the network. The network is shared, paths change, and other flows come and go.

### 2.1 The Sender Does Not Know the Bottleneck

Suppose sender A sends data to C and also to F. A path to C might have a bottleneck of 2 Gbps, while a path to F might have a bottleneck of 10 Gbps. A does not automatically know these numbers.

Worse, the bottleneck can depend on the path. A packet to the same destination might take different routes at different times, with different bottleneck links. The sender cannot simply look at the network and read off the correct rate.

### 2.2 Shared Links Create Fairness Problems

Now suppose multiple flows share links. Flow A to F and flow B to E might share a link of capacity 1 Gbps. A fair allocation might give each flow 0.5 Gbps, but how do A and B know that? Neither sender sees the whole network.

Adding a third flow can make the problem more complicated. A new flow may force one existing flow to slow down, which may free capacity on another link and allow a different flow to speed up. Flows that do not share a link can still affect each other indirectly through these chains of interactions.

Fairness is also subjective. What does "fair" mean? Equal shares? Proportional shares? Priority for some traffic? There is no single obvious answer.

### 2.3 It Is a Global Problem Without a Global View

To compute the truly optimal rates, you would need a global view of the network: all links, all flows, all paths, and all current demands. Real end hosts do not have that view.

Each host only sees its own connection. It sees ACKs, losses, and delays, but it does not see the full topology or what other flows are doing. Congestion control must therefore be a distributed algorithm that works without global knowledge.

This is what makes congestion control harder than many resource allocation problems in operating systems. A CPU scheduler knows which processes are running on its machine. A TCP sender does not know which other connections share its bottleneck link.

### 2.4 Congestion Control as Resource Allocation

Congestion control is a form of **resource allocation**. Bandwidth is a limited resource, and many flows want to use it. The goal is to allocate bandwidth in a way that is efficient and fair.

This resembles CPU scheduling or memory allocation, but it is harder because:

- The network topology is unknown to the sender.
- The set of flows changes over time.
- One flow's behavior can affect distant flows.
- There is no central controller with a global view.

---

## 3. Design Goals and the Solution Space

Any congestion control scheme must balance several goals.

### 3.1 Four Goals to Balance

1. **Avoid congestion.**  
   Do not overload the network. Do not let queues and delays explode.

2. **Do not underutilize the network.**  
   Sending nothing avoids congestion, but it wastes bandwidth. We want to use capacity efficiently.

3. **Provide fairness.**  
   One flow should not hog all the bandwidth and starve everyone else. Fairness is subjective, but some notion of fairness is needed.

4. **Be practical.**  
   The algorithm must be implementable at end hosts without a global view of the network. A theoretical optimum that requires global knowledge is not useful.

These goals conflict. Sending more data improves utilization but risks congestion. Giving one flow more bandwidth may make another flow unhappy. Congestion control is therefore a trade-off, not a single maximization problem.

### 3.2 Reservations

One possible solution is **reservations**, similar to circuit switching. A flow reserves bandwidth before sending data. The network admits the reservation only if capacity is available. When the flow finishes, it releases the bandwidth.

Reservations can prevent congestion because the network refuses to admit more traffic than it can handle. But reservations have problems:

- The sender must know how much bandwidth it needs ahead of time.
- The modern Internet is packet-switched, not circuit-switched, so reservations are hard to deploy globally.
- Reserved bandwidth may go unused, which is inefficient.

### 3.3 Pricing

Another idea is **pricing**. If the network is congested, using it costs more. If the network is empty, using it is cheap. This is analogous to congestion pricing on highways: express lanes cost more when traffic is heavy.

Pricing can reduce demand during congestion, but it requires a business model and payment tracking that the Internet does not have. IP packets do not carry "how much I paid" information. For better or worse, pricing is not the approach the Internet adopted.

### 3.4 Dynamic Adjustment

The approach used by the modern Internet is **dynamic adjustment**. Each sender observes congestion and adjusts its sending rate:

- If the network seems congested, slow down.
- If the network seems open, increase or maintain the rate.

This is decentralized. Every host runs the algorithm independently. It does not require reservations or pricing. But it relies on **good citizenship**: if everyone slows down when congestion occurs, the network remains stable. If many senders ignore the signal and keep sending at full speed, congestion collapse can return.

Dynamic adjustment is the approach TCP congestion control uses. The next lecture studies how it actually works.

---

## 4. Summary

This lecture introduced the motivation, constraints, and design space for congestion control:

- Congestion causes queueing delay and packet loss, and delay rises sharply before utilization peaks.
- Original TCP lacked congestion control, contributing to the 1986 congestion collapse; congestion control was later added at end hosts.
- It is hard because senders lack a global view, bottlenecks and paths can shift, and flows interact across shared links.
- Designs must balance avoiding congestion, avoiding underutilization, fairness, and practicality — explaining why reservations and pricing were not adopted as the general Internet mechanism.
- The Internet relies on **dynamic adjustment**: detect congestion and back off, depending on senders acting as good citizens.

The next step is to study concrete congestion control algorithms: how TCP detects congestion, increases its rate, and backs off under overload.
